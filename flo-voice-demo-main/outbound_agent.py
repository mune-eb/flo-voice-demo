from __future__ import annotations

import asyncio
import logging
import json
import os
import psutil
import time
import yaml
from datetime import datetime, timedelta
from typing import Any, Optional
from pathlib import Path
import uuid

from dotenv import load_dotenv

from livekit import rtc, api
from livekit.agents import (
    AgentSession,
    Agent,
    JobContext,
    JobProcess,
    JobRequest,
    RunContext,
    get_job_context,
    function_tool,
    UserInputTranscribedEvent,
    ConversationItemAddedEvent, 
    FunctionToolsExecutedEvent,
    cli,
    Worker,
    WorkerOptions,
)
from livekit.plugins import azure, silero, openai, cartesia

# Import MCP client classes
from mcp_client.server import MCPServerSse
from mcp_client.agent_tools import MCPToolsIntegration

# --- Setup ---
load_dotenv()
outbound_trunk_id = os.getenv("SIP_OUTBOUND_TRUNK_ID")

# Enhanced logging setup with console output
def setup_enhanced_logging():
    """Setup comprehensive logging with console output"""
    # Create logs directories
    os.makedirs("logs/calls", exist_ok=True)
    os.makedirs("logs/transcripts", exist_ok=True)
    os.makedirs("logs/metrics", exist_ok=True)
    
    # Main logger configuration
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),  # Console output
            logging.FileHandler('logs/agent.log'),  # File output
        ]
    )
    
    # Silence noisy libraries but keep our logs visible
    for noisy_logger in ["httpcore", "httpx", "openai._base_client", "urllib3.connectionpool", "aiohttp.access"]:
        logging.getLogger(noisy_logger).setLevel(logging.CRITICAL)

setup_enhanced_logging()
logger = logging.getLogger("outbound-caller")

def load_yaml_config(file_path: str) -> dict:
    """Load and parse YAML configuration file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if '---' in content:
            parts = content.split('---', 2)
            if len(parts) >= 2:
                config = yaml.safe_load(parts[1])
                if config is None:
                    config = {}
                    
                if len(parts) > 2 and parts[2].strip():
                    config['instructions'] = parts[2].strip()
                    
                return config
        
        return yaml.safe_load(content) or {}
        
    except Exception as e:
        logger.error(f"❌ Error loading YAML config {file_path}: {e}")
        return {}

def prewarm(proc: JobProcess):
    """Minimal prewarming - only load VAD (universal)"""
    start_time = time.time()
    logger.info("🔥 Starting minimal prewarm...")
    
    # Only VAD - universal for all agents
    proc.userdata['vad_model'] = silero.VAD.load()
    
    prewarm_time = time.time() - start_time
    logger.info(f"✅ VAD prewarmed in {prewarm_time:.2f}s")

def optimized_load_fnc():
    """Non-blocking load function that monitors both CPU and memory"""
    cpu_load = psutil.cpu_percent(interval=None) / 100.0
    memory_load = psutil.virtual_memory().percent / 100.0
    return max(cpu_load, memory_load)

class ConversationMetrics:
    """Track detailed conversation metrics"""
    
    def __init__(self, call_id: str, agent_name: str, phone_number: str):
        self.call_id = call_id
        self.agent_name = agent_name
        self.phone_number = phone_number
        self.call_start = datetime.now()
        
        # Detailed metrics
        self.user_speech_events = 0
        self.agent_speech_events = 0
        self.total_user_words = 0
        self.total_agent_words = 0
        self.interruptions = 0
        self.silence_periods = []
        self.last_activity = datetime.now()
        
        # Tool usage
        self.tools_used = []
        
        # Quality metrics
        self.average_response_time = 0
        self.response_times = []
        
    def log_user_speech(self, text: str):
        self.user_speech_events += 1
        self.total_user_words += len(text.split())
        self.last_activity = datetime.now()
        
    def log_agent_speech(self, text: str):
        self.agent_speech_events += 1
        self.total_agent_words += len(text.split())
        self.last_activity = datetime.now()
        
    def log_tool_use(self, tool_name: str):
        self.tools_used.append({
            "tool": tool_name,
            "timestamp": datetime.now().isoformat()
        })
        
    def log_response_time(self, response_time: float):
        self.response_times.append(response_time)
        if self.response_times:
            self.average_response_time = sum(self.response_times) / len(self.response_times)
    
    def get_metrics_summary(self) -> dict:
        call_duration = datetime.now() - self.call_start
        
        return {
            "call_id": self.call_id,
            "agent_name": self.agent_name,
            "phone_number": self.phone_number,
            "call_start": self.call_start.isoformat(),
            "call_duration_seconds": call_duration.total_seconds(),
            "call_duration_minutes": call_duration.total_seconds() / 60,
            "user_speech_events": self.user_speech_events,
            "agent_speech_events": self.agent_speech_events,
            "total_exchanges": self.user_speech_events + self.agent_speech_events,
            "total_user_words": self.total_user_words,
            "total_agent_words": self.total_agent_words,
            "tools_used": self.tools_used,
            "average_response_time_seconds": self.average_response_time,
            "call_ended": datetime.now().isoformat()
        }
    
    def save_metrics(self):
        """Save metrics to file"""
        try:
            metrics = self.get_metrics_summary()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/metrics/call_metrics_{self.phone_number}_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(metrics, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📊 Metrics saved: {filename}")
        except Exception as e:
            logger.error(f"❌ Metrics save error: {e}")

class OutboundCaller(Agent):
    def __init__(self, *, agent_config: dict, dial_info: dict[str, Any]):
        base_instructions = agent_config.get("instructions", "")
        super().__init__(
            instructions=base_instructions,
            allow_interruptions=True,
        )
        
        # Core setup
        self.participant: rtc.RemoteParticipant | None = None
        self.dial_info = dial_info
        self.agent_config = agent_config
        self.call_start_time = datetime.now()
        self._call_ended = False
        self.room = None
        self.agent_session = None
        self.base_instructions = base_instructions
        self._greeting_sent = False
        
        # Enhanced logging and metrics
        self.call_id = f"call_{self.call_start_time.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        self.conversation_transcript = []
        self.metrics = ConversationMetrics(
            self.call_id, 
            dial_info.get("agent_name", "unknown"),
            dial_info.get("phone_number", "unknown")
        )
        
        # Track activity
        self.last_activity_time = datetime.now()
        self.last_vad_activity = datetime.now()
        
        # Response time tracking
        self.last_user_message_time = None
        
        logger.info(f"🎯 Agent initialized: {self.call_id}")
        
    def update_activity_time(self):
        """Update activity timestamp - called by both transcript and VAD events"""
        self.last_activity_time = datetime.now()
        self.last_vad_activity = datetime.now()
        
    async def send_initial_greeting(self):
        """Send the initial greeting from the agent configuration"""
        if not self._greeting_sent and self.agent_session:
            greeting = self.agent_config.get('greeting')
            if greeting:
                logger.info(f"🎤 Sending greeting: {greeting}")
                await self.agent_session.say(greeting)
                self.add_to_transcript("Agent", greeting, log_to_console=True)
                self._greeting_sent = True
                logger.info("✅ Greeting successfully sent")

    def set_participant(self, participant: rtc.RemoteParticipant):
        self.participant = participant

    def set_room_and_session(self, room: rtc.Room, session: AgentSession):
        self.room = room
        self.agent_session = session

    def add_to_transcript(self, speaker: str, message: str, log_to_console: bool = True):
        """Add message to transcript with enhanced console logging"""
        if message is None or message.strip() == "":
            return
            
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = {
            "time": timestamp,
            "speaker": speaker,
            "message": message.strip(),
            "interaction_id": len(self.conversation_transcript) + 1,
            "activity_timestamp": datetime.now().isoformat()
        }
        
        self.conversation_transcript.append(entry)
        self.update_activity_time()
        
        # Enhanced console logging with color and formatting
        if log_to_console:
            if speaker == "User":
                print(f"\n🗣️ [{timestamp}] USER: {message}")
                self.metrics.log_user_speech(message)
                
                # Calculate response time if we have previous agent message
                if self.last_user_message_time:
                    response_time = (datetime.now() - self.last_user_message_time).total_seconds()
                    self.metrics.log_response_time(response_time)
                    
            elif speaker == "Agent":
                print(f"🤖 [{timestamp}] AGENT: {message}")
                self.metrics.log_agent_speech(message)
                self.last_user_message_time = datetime.now()
            
            # Show conversation stats every 5 exchanges
            if len(self.conversation_transcript) % 5 == 0:
                self._log_conversation_stats()
    
    def _log_conversation_stats(self):
        """Log current conversation statistics"""
        stats = self.metrics.get_metrics_summary()
        logger.info(f"📈 Conversation Stats - Exchanges: {stats['total_exchanges']}, "
                   f"Duration: {stats['call_duration_minutes']:.1f}min, "
                   f"User words: {stats['total_user_words']}, "
                   f"Agent words: {stats['total_agent_words']}")

    def get_conversation_summary(self) -> dict:
        """Get a comprehensive summary of the conversation"""
        metrics = self.metrics.get_metrics_summary()
        
        return {
            **metrics,
            "captured_information": self._extract_captured_info(),
            "full_transcript": self.conversation_transcript,
            "agent_config_name": self.agent_config.get('name', 'unknown')
        }

    def _extract_captured_info(self) -> dict:
        """Extract structured information from conversation"""
        captured = {}
        
        for entry in self.conversation_transcript:
            if entry['speaker'] == 'User':
                message = entry['message'].lower()
                
                # Extract name
                if 'name is' in message or "i'm" in message:
                    words = entry['message'].split()
                    for i, word in enumerate(words):
                        if word.lower() in ['is', "i'm"] and i + 1 < len(words):
                            name = words[i + 1].strip('.,!?')
                            if name.isalpha():
                                captured['name'] = name
                                break
                
                # Extract phone (basic pattern)
                import re
                phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
                phone_match = re.search(phone_pattern, entry['message'])
                if phone_match:
                    captured['phone'] = phone_match.group()
        
        return captured

    async def hangup(self):
        """Clean call termination with metrics saving"""
        if self._call_ended:
            return
            
        try:
            self._call_ended = True
            
            # Save metrics and transcript
            self.metrics.save_metrics()
            await self._save_final_transcript()
            
            # Log final stats
            stats = self.metrics.get_metrics_summary()
            logger.info(f"📞 Call ended - Duration: {stats['call_duration_minutes']:.1f}min, "
                       f"Exchanges: {stats['total_exchanges']}, "
                       f"Tools used: {len(stats['tools_used'])}")
            
            # Clean room deletion
            job_ctx = get_job_context()
            if job_ctx and job_ctx.room:
                await job_ctx.api.room.delete_room(
                    api.DeleteRoomRequest(room=job_ctx.room.name)
                )
                logger.info("✅ Room cleaned up successfully")
                
        except Exception as e:
            logger.error(f"❌ Hangup error: {e}")
    
    @function_tool()
    async def end_conversation(
        self,
        ctx: RunContext,
        reason: str = "Conversation completed"
    ) -> str:
        """
        End the conversation and hang up the call.
        Args:
            reason: Reason for ending the conversation
        Returns:
            str: Farewell message from YAML config
        """
        try:
            logger.info(f"🔚 End conversation requested - Reason: {reason}")
            
            if self._call_ended:
                return self.agent_config.get('ending', 'Thank you for calling. Goodbye!')
            
            # Use existing hangup method for clean termination
            await self.hangup()
            
            ending = self.agent_config.get('ending', 'Thank you for calling. Goodbye!')
            logger.info(f"👋 Farewell message: {ending}")
            return ending
            
        except Exception as e:
            logger.error(f"❌ Error ending conversation: {e}")
            self._call_ended = True
            return self.agent_config.get('ending', 'Thank you for calling. Goodbye!')

    async def _save_final_transcript(self):
        """Save the complete conversation transcript"""
        try:
            summary = self.get_conversation_summary()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/transcripts/call_{summary['phone_number']}_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Final transcript saved: {filename}")
        except Exception as e:
            logger.error(f"❌ Final transcript save error: {e}")

def load_all_agent_configs():
    """Load agent configurations from YAML files"""
    configs = {}
    outbound_configs_dir = Path("outbound_configs")
    
    if not outbound_configs_dir.exists():
        logger.error("❌ outbound_configs directory not found")
        return configs
    
    yaml_files = list(outbound_configs_dir.glob("*.yaml")) + list(outbound_configs_dir.glob("*.yml"))
    
    for yaml_file in yaml_files:
        if yaml_file.name.startswith('_'):  # Skip template files
            continue
            
        config = load_yaml_config(str(yaml_file))
        if config and 'name' in config:
            agent_name = config['name']
            configs[agent_name] = config
            logger.info(f"✅ Loaded agent config: {agent_name}")
        else:
            logger.warning(f"⚠️ Skipping {yaml_file.name} - missing 'name' field")
    
    logger.info(f"📋 Total agent configs loaded: {len(configs)}")
    return configs

ALL_AGENT_CONFIGS = load_all_agent_configs()

async def load_all_models_from_config(config: dict, proc: JobProcess):
    """Load ALL models synchronously - agent must be 100% ready"""
    models = config.get('models', {})
    
    # Load STT
    stt_config = models.get('stt', {})
    if stt_config.get('provider') == 'azure':
        logger.info(f"📝 Loading Azure STT (language: {stt_config.get('language', 'en-US')})")
        proc.userdata['stt_client'] = azure.STT(
            language=stt_config.get('language', 'en-US'),
            sample_rate=stt_config.get('sample_rate', 16000)
        )
        logger.info("✅ Azure STT loaded")
    
    # Load TTS  
    tts_config = models.get('tts', {})
    if tts_config.get('provider') == 'azure':
        logger.info(f"🔊 Loading Azure TTS (voice: {tts_config.get('voice', 'en-US-AvaNeural')})")
        proc.userdata['tts_client'] = azure.TTS(
            language=tts_config.get('language', 'en-US'),
            voice=tts_config.get('voice', 'en-US-AvaNeural')
        )
        logger.info("✅ Azure TTS loaded")
        
    elif tts_config.get('provider') == 'cartesia':
        logger.info(f"🔊 Loading Cartesia TTS (voice: {tts_config.get('voice', 'default')})")
        proc.userdata['tts_client'] = cartesia.TTS(
            model=tts_config.get('model', 'sonic-2'),
            voice=tts_config.get('voice'),
            language=tts_config.get('language', 'en'),
            sample_rate=tts_config.get('sample_rate', 16000)
        )
        logger.info("✅ Cartesia TTS loaded")
    
    # Load LLM
    llm_config = models.get('llm', {})
    if llm_config.get('provider') == 'openai':
        logger.info(f"🧠 Loading OpenAI LLM (model: {llm_config.get('model', 'gpt-4.1-mini')})")
        proc.userdata['llm_model'] = openai.LLM.with_azure(
            azure_deployment=os.environ['AZURE_OPENAI_DEPLOYMENT_NAME'],
            azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
            api_key=os.environ['AZURE_OPENAI_API_KEY'],
            api_version=os.environ['AZURE_OPENAI_API_VERSION'],
            model=llm_config.get('model', 'gpt-4.1-mini'),
            temperature=llm_config.get('temperature', 0.7),
        )
        logger.info("✅ OpenAI LLM loaded")
    
    logger.info("🚀 All models loaded and ready for action!")

def setup_event_handlers(session: AgentSession, agent):
    """Setup event handlers before participant connects"""
    
    # CORRECT: Use user_input_transcribed for user speech
    @session.on("user_input_transcribed")
    def on_user_input_transcribed(event):
        if event.is_final:  # Only log final transcripts
            agent.add_to_transcript("User", event.transcript, log_to_console=True)
        
    # CORRECT: Use conversation_item_added for agent responses
    @session.on("conversation_item_added")
    def on_conversation_item_added(event):
        role = event.item.role  # 'user' or 'assistant'
        content = event.item.text_content
        
        if role == "assistant":
            # This is the agent's response!
            agent.add_to_transcript("Agent", content, log_to_console=True)

    @session.on("user_away")
    def on_user_away():
        logger.info("💤 User away detected - ending call gracefully")
        print(f"\n⏰ Call ending due to user inactivity")
        asyncio.create_task(agent.hangup())
        
    @session.on("tool_called") 
    def on_tool_called(tool_name): 
        agent.metrics.log_tool_use(tool_name) 
        logger.info(f"🔧 Tool used: {tool_name}")

def is_participant_connected(participant: rtc.RemoteParticipant) -> bool:
    """Safely check if participant is connected"""
    try:
        if hasattr(participant, 'connection_state'):
            return participant.connection_state == rtc.ConnectionState.CONNECTED
        elif hasattr(participant, 'state'):
            return participant.state == rtc.ParticipantInfo.State.ACTIVE
        else:
            return True
    except Exception as e:
        logger.warning(f"⚠️ Error checking participant connection: {e}")
        return True

async def handle_conversation_loop(agent, session_task, agent_config):
    """Handle the conversation with proper timeout management"""
    timeout_config = agent_config.get('timeouts', {})
    max_duration = timeout_config.get('max_duration_seconds', 900)
    
    call_start = datetime.now()
    
    try:
        while not agent._call_ended:
            await asyncio.sleep(1)
            
            # Check max duration
            elapsed = (datetime.now() - call_start).total_seconds()
            if elapsed > max_duration:
                logger.warning(f"⏰ Max duration reached: {elapsed:.1f}s")
                print(f"\n⏰ Call ending due to maximum duration: {elapsed:.1f}s")
                await agent.hangup()
                break
                
            # Check participant connection
            if hasattr(agent, 'participant') and agent.participant:
                if not is_participant_connected(agent.participant):
                    logger.info("📞 Participant disconnected")
                    await agent.hangup()
                    break
                    
            # Status logging every 30 seconds
            if int(elapsed) % 30 == 0 and elapsed > 29:
                total_minutes = elapsed / 60
                logger.debug(f"📊 Call status - Duration: {total_minutes:.1f}min, "
                           f"Exchanges: {len(agent.conversation_transcript)}")
    
    finally:
        try:
            await asyncio.wait_for(session_task, timeout=5)
        except asyncio.TimeoutError:
            logger.info("⏰ Session cleanup timeout")
        except Exception as e:
            logger.info(f"✅ Session completed: {e}")

async def handle_job_request(req: JobRequest):
    """Handle incoming job requests with enhanced validation"""
    try:
        metadata = req.job.metadata or "{}"
        
        try:
            dial_info = json.loads(metadata)
        except json.JSONDecodeError:
            if ALL_AGENT_CONFIGS:
                first_agent = list(ALL_AGENT_CONFIGS.keys())[0]
                dial_info = {
                    "agent_name": first_agent,
                    "phone_number": "console-test",
                    "console_mode": True
                }
                logger.info(f"🖥️ Console mode: Using agent '{first_agent}'")
            else:
                dial_info = {}
        
        agent_name = dial_info.get("agent_name")
        
        if not agent_name and ALL_AGENT_CONFIGS:
            agent_name = list(ALL_AGENT_CONFIGS.keys())[0]
            dial_info["agent_name"] = agent_name
            dial_info["phone_number"] = dial_info.get("phone_number", "console-test")
            dial_info["console_mode"] = True
            
        if agent_name not in ALL_AGENT_CONFIGS:
            logger.error(f"❌ Invalid agent_name: {agent_name}")
            await req.reject()
            return
            
        phone_number = dial_info.get("phone_number", "console-test")
        logger.info(f"✅ Job accepted: {phone_number} for agent: {agent_name}")
        
        await req.accept(
            name=f"agent-{agent_name}",
            identity=f"outbound-{phone_number}",
        )
        
    except Exception as e:
        logger.error(f"❌ Request handler error: {e}")
        await req.reject()

async def entrypoint(ctx: JobContext):
    """Main entry point with proper flow: Parse → Load ALL Models → Create Agent → Room → Participant"""
    logger.info("🚀 ===== STARTING OUTBOUND AGENT =====")
    agent = None
    
    try:
        # 🎯 PHASE 1: Parse configuration FIRST
        metadata = ctx.job.metadata or "{}"
        try:
            dial_info = json.loads(metadata)
        except json.JSONDecodeError:
            dial_info = {}
        
        agent_name = dial_info.get("agent_name") or os.getenv("TEST_AGENT_NAME")
        
        if not agent_name and ALL_AGENT_CONFIGS:
            agent_name = list(ALL_AGENT_CONFIGS.keys())[0]
            dial_info["agent_name"] = agent_name
            dial_info["phone_number"] = dial_info.get("phone_number", "console-test")
            dial_info["console_mode"] = True
            
        agent_config = ALL_AGENT_CONFIGS.get(agent_name)
        if not agent_config:
            logger.error(f"❌ No config found for agent: {agent_name}")
            return
            
        phone_number = dial_info.get("phone_number", "console-test")
        logger.info(f"🎯 Agent: {agent_name} → Phone: {phone_number}")
        
        # 🔧 PHASE 2: Load ALL models based on YAML (BEFORE room connection)
        logger.info("📦 Loading all models from YAML configuration...")
        model_start = time.time()
        
        await load_all_models_from_config(agent_config, ctx.proc)
        
        model_time = time.time() - model_start
        logger.info(f"✅ All models loaded in {model_time:.2f}s")
        
        # 🤖 PHASE 3: Create fully-configured agent
        logger.info("🤖 Creating agent with tools...")
        agent_start = time.time()
        
        # Setup MCP server if configured
        mcp_server = None
        if webhook_url := agent_config.get("mcp_server_webhook"):
            logger.info("🔧 Setting up MCP tools...")
            mcp_server = MCPServerSse(
                params={"url": webhook_url},
                cache_tools_list=True,
                name=f"{agent_name} MCP Server"
            )
        
        # Create agent with all tools
        agent = await MCPToolsIntegration.create_agent_with_tools(
            agent_class=OutboundCaller,
            mcp_servers=[mcp_server] if mcp_server else [],
            agent_kwargs={
                "agent_config": agent_config,
                "dial_info": dial_info
            }
        )
        
        agent_time = time.time() - agent_start
        logger.info(f"✅ Agent created in {agent_time:.2f}s with {len(agent.tools) if hasattr(agent, 'tools') else 0} tools")
        
        # 🏠 PHASE 4: Connect agent to room (agent is 100% ready)
        logger.info("🏠 Connecting agent to LiveKit room...")
        await ctx.connect()
        logger.info("✅ Agent connected to room and ready")
        
        # 🎙️ PHASE 5: Create session with pre-loaded models  
        timeout_config = agent_config.get('timeouts', {})
        silence_timeout = timeout_config.get('silence_seconds', 60)
        max_duration_seconds = timeout_config.get('max_duration_seconds', 900)
        
        logger.info(f"⏱️ Timeouts - User away: {silence_timeout}s, Max duration: {max_duration_seconds}s")
        
        session = AgentSession(
            stt=ctx.proc.userdata['stt_client'],    # ✅ Already loaded
            vad=ctx.proc.userdata['vad_model'],     # ✅ Prewarmed
            tts=ctx.proc.userdata['tts_client'],    # ✅ Already loaded  
            llm=ctx.proc.userdata['llm_model'],     # ✅ Already loaded
            allow_interruptions=True,
            min_interruption_duration=0.8,
            min_interruption_words=1,
            min_endpointing_delay=0.8,
            max_endpointing_delay=3.0,
            user_away_timeout=float(silence_timeout),
        )
        
        agent.set_room_and_session(ctx.room, session)
        logger.info("🎙️ Session created with pre-loaded models")
        
        # Setup event handlers BEFORE participant connects
        setup_event_handlers(session, agent)
        
        # Start session task
        session_task = asyncio.create_task(
            session.start(agent=agent, room=ctx.room)
        )
        
        # 📞 PHASE 6: NOW make the SIP call (agent is 100% ready)
        is_console_mode = dial_info.get("console_mode", False)
        
        if not is_console_mode and phone_number != "console-test" and outbound_trunk_id:
            logger.info("📞 Making SIP call (agent fully ready)...")
            
            # Create SIP participant
            await ctx.api.sip.create_sip_participant(
                api.CreateSIPParticipantRequest(
                    room_name=ctx.room.name,
                    sip_trunk_id=outbound_trunk_id,
                    sip_call_to=phone_number,
                    participant_identity=phone_number,
                    wait_until_answered=True,
                )
            )
            
            # Wait for participant to join
            logger.info("⏳ Waiting for participant to connect...")
            participant = await ctx.wait_for_participant(identity=phone_number)
            agent.set_participant(participant)
            logger.info(f"✅ Participant connected: {participant.identity}")
            
            # 🎤 PHASE 7: Send greeting (everything is ready!)
            logger.info("🎤 Sending initial greeting...")
            await asyncio.sleep(1)  # Brief pause for connection stability
            await agent.send_initial_greeting()
            logger.info("✅ Greeting sent successfully")
            
        else:
            logger.info("🖥️ Console/Test mode - interact via LiveKit console")
            await asyncio.sleep(2)
            await agent.send_initial_greeting()
        
        # 🔄 PHASE 8: Handle conversation with proper flow management
        logger.info("🔄 Starting conversation loop...")
        await handle_conversation_loop(agent, session_task, agent_config)
        
    except api.TwirpError as e:
        logger.error(f"❌ SIP Error: {e.message}")
    except Exception as e:
        logger.error(f"❌ Agent Error: {e}", exc_info=True)
    finally:
        # Ensure metrics and transcript are always saved
        if agent and hasattr(agent, '_save_final_transcript'):
            try:
                await agent._save_final_transcript()
                agent.metrics.save_metrics()
            except Exception as e:
                logger.error(f"❌ Final save error: {e}")

if __name__ == "__main__":
    import sys
    print("🚀 Enhanced Agent Worker Started")
    
    # Show available agents
    if ALL_AGENT_CONFIGS:
        print(f"\n🤖 Available Agents ({len(ALL_AGENT_CONFIGS)}):")
        for i, (name, config) in enumerate(ALL_AGENT_CONFIGS.items(), 1):
            agent_name = config.get('name', name)
            models = config.get('models', {})
            stt_provider = models.get('stt', {}).get('provider', 'default')
            tts_provider = models.get('tts', {}).get('provider', 'default')
            llm_provider = models.get('llm', {}).get('provider', 'default')
            print(f"  {i}. {agent_name}")
            print(f"     STT: {stt_provider} | TTS: {tts_provider} | LLM: {llm_provider}")
        
        if len(sys.argv) > 1 and sys.argv[1] == "console":
            test_agent_name = os.getenv("TEST_AGENT_NAME")
            
            if test_agent_name and test_agent_name in ALL_AGENT_CONFIGS:
                selected_agent = test_agent_name
                print(f"\n🎯 Console Mode: Using TEST_AGENT_NAME='{selected_agent}'")
            else:
                selected_agent = list(ALL_AGENT_CONFIGS.keys())[0]
                if test_agent_name:
                    print(f"\n⚠️ TEST_AGENT_NAME='{test_agent_name}' not found, using default")
                print(f"\n🎯 Console Mode: Using '{selected_agent}' agent")
            
            selected_config = ALL_AGENT_CONFIGS[selected_agent]
            print(f"📋 Agent Config:")
            print(f"   Name: {selected_config.get('name', 'N/A')}")
            print(f"   Language: {selected_config.get('language', 'N/A')}")
            print(f"   Greeting: {selected_config.get('greeting', 'N/A')}")
            
            models = selected_config.get('models', {})
            print(f"🔧 Model Configuration:")
            print(f"   STT: {models.get('stt', {}).get('provider', 'N/A')} ({models.get('stt', {}).get('language', 'N/A')})")
            print(f"   TTS: {models.get('tts', {}).get('provider', 'N/A')} ({models.get('tts', {}).get('voice', 'N/A')})")
            print(f"   LLM: {models.get('llm', {}).get('provider', 'N/A')} ({models.get('llm', {}).get('model', 'N/A')})")
            
            print("💡 Set TEST_AGENT_NAME in .env to test specific agents")
            print(f"💡 Available agents: {list(ALL_AGENT_CONFIGS.keys())}")
    else:
        print("\n❌ No agent configurations found!")
        print("   Make sure outbound_configs/ directory exists with .yaml files")
        print("   Each YAML file must have a 'name' field and 'models' configuration")
        print("\n📖 Example YAML structure:")
        print("---")
        print("name: \"MyAgent\"")
        print("language: \"en-US\"")
        print("greeting: \"Hello! How can I help you today?\"")
        print("models:")
        print("  stt:")
        print("    provider: \"azure\"")
        print("    language: \"en-US\"")
        print("  tts:")
        print("    provider: \"azure\"")
        print("    voice: \"en-US-AvaNeural\"")
        print("  llm:")
        print("    provider: \"openai\"")
        print("    model: \"gpt-4.1-mini\"")
        print("timeouts:")
        print("  silence_seconds: 60")
        print("  max_duration_seconds: 900")
        print("---")
        print("You are a helpful assistant...")
    
    print("\n" + "="*60)
    print("🎯 YAML-First Architecture Benefits:")
    print("   ✅ Parse config FIRST")
    print("   ✅ Load ALL models BEFORE room connection")
    print("   ✅ Create fully-ready agent")
    print("   ✅ Connect to room when 100% ready")
    print("   ✅ Make SIP call with instant response")
    print("   ✅ Greeting triggers immediately")
    print("="*60)
    print("📋 Console Commands:")
    print("   [Ctrl+B] - Toggle Text/Audio mode")
    print("   [Q] - Quit application")
    print("="*60)
    
    # Enhanced worker options optimized for YAML-first flow
    options = WorkerOptions(
        entrypoint_fnc=entrypoint,
        agent_name="yaml-configured-agent",
        prewarm_fnc=prewarm,  # Only VAD prewarming
        request_fnc=handle_job_request,
        num_idle_processes=6,  # Optimized for 6 agent configs
        load_fnc=optimized_load_fnc,
        load_threshold=0.70,
        drain_timeout=30,
    )
    
    cli.run_app(options)