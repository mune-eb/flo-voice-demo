#!/usr/bin/env python3
"""
INBOUND ONLY Agent - Healthcare Customer Care
Handles only inbound SIP calls for healthcare appointments
"""

from __future__ import annotations

import asyncio
import logging
import json
import os
import psutil
import time
import aiohttp
import pytz
from datetime import datetime
from typing import Any
import tempfile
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
    cli,
    Worker,
    WorkerOptions,
    ToolError,
)
from livekit.plugins import azure, silero, openai, google, cartesia


from mcp_client.server import MCPServerSse
from mcp_client.agent_tools import MCPToolsIntegration

import yaml  


load_dotenv()
inbound_trunk_id = os.getenv("SIP_EN_INBOUND_TRUNK_ID")  

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('logs/inbound_en_agent.log', mode='a')
        ]
    )
    
    # Set specific log levels for noisy libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("azure").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
    logging.getLogger("cartesia").setLevel(logging.WARNING)
    logging.getLogger("livekit").setLevel(logging.INFO)

# Initialize logging and logger
setup_logging()
logger = logging.getLogger("inbound-healthcare-en")  

def prewarm(proc: JobProcess):
    """Prewarm models in the process"""
    start_time = time.time()
    logger.info("Starting prewarm process...")
    
    proc.userdata['vad_model'] = silero.VAD.load()
    proc.userdata['stt_client'] = azure.STT(language='en-US', sample_rate=16000)  
    proc.userdata['tts_client'] = cartesia.TTS(
       model="sonic-2",
       voice="38aabb6a-f52b-4fb0-a3d1-988518f4dc06",
       language="en",  
       sample_rate=16000
    )
    proc.userdata['llm_model'] = openai.LLM.with_azure(
        azure_deployment=os.environ['AZURE_OPENAI_DEPLOYMENT_NAME'],
        azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
        api_key=os.environ['AZURE_OPENAI_API_KEY'],
        api_version=os.environ['AZURE_OPENAI_API_VERSION'],
        model='gpt-4.1-mini',
        temperature=0.7,
    )
    
    prewarm_time = time.time() - start_time
    logger.info(f"Prewarm completed in {prewarm_time:.2f}s")

async def handle_job_request(req: JobRequest):
    """Handle incoming INBOUND job requests with validation"""
    try:
        logger.info("Received job request")
        logger.debug(f"Job metadata: {req.job.metadata}")
        
        dial_info = json.loads(req.job.metadata)
        agent_name = dial_info.get("agent_name")
        
        logger.info(f"Agent name from metadata: {agent_name}")
        
        if agent_name != "healthcare_customer_care_en":  
            logger.warning(f"Rejecting non-English healthcare job: {agent_name}")
            await req.reject()
            return
            
        logger.info(f"Accepting English healthcare job for caller: {dial_info.get('phone_number', 'unknown')}")
        await req.accept(
            name=f"inbound-healthcare-en-agent",
            identity=f"inbound-healthcare-en",
        )
    except Exception as e:
        logger.error(f"Request handler error: {e}")
        await req.reject()

class InboundHealthcareAgent(Agent):
    def __init__(self, *, agent_config: dict, dial_info: dict[str, Any]):
        # Build dynamic instructions with conversation context
        base_instructions = agent_config.get("instructions", "")
        
        super().__init__(
            instructions=base_instructions,
            allow_interruptions=True,
        )
        self.participant: rtc.RemoteParticipant | None = None
        self.dial_info = dial_info
        self.agent_config = agent_config
        self.conversation_transcript = []
        self.call_start_time = datetime.now()
        self._call_ended = False
        self.room = None
        self.agent_session = None
        self.base_instructions = base_instructions
        
        # Patient information tracking for context
        self.patient_info = {
            "name": None,
            "phone": None,
            "reason": None,
            "preferred_date": None,
            "preferred_time": None,
            "appointment_booked": False
        }

    def get_conversation_context(self) -> str:
        """Generate conversation context for the LLM"""
        if not self.conversation_transcript:
            return ""
        
        # Get last 10 messages for context (to avoid token limits)
        recent_messages = self.conversation_transcript[-10:]
        
        context_lines = ["\n## AKTUELLE GESPRÄCHSHISTORIE (für Kontext):"]
        for entry in recent_messages:
            context_lines.append(f"- {entry['speaker']}: {entry['message']}")
        
        # Add patient information context
        context_lines.append("\n## BEREITS ERFASSTE PATIENTENINFORMATIONEN:")
        for key, value in self.patient_info.items():
            if value:
                context_lines.append(f"- {key}: {value}")
        
        context_lines.append("\n## WICHTIG: Nutze diese Informationen, um Wiederholungen zu vermeiden und den Gesprächsfluss fortzusetzen.\n")
        
        return "\n".join(context_lines)

    def update_instructions_with_context(self):
        """Update agent instructions with current conversation context"""
        context = self.get_conversation_context()
        new_instructions = self.base_instructions + context
        
        # Update the agent's instructions
        self._instructions = new_instructions
        
        # If we have an active session, update it too
        if self.agent_session and hasattr(self.agent_session, '_llm'):
            # This will be used in the next LLM call
            logger.debug("Updated instructions with conversation context")

    def extract_patient_info(self, speaker: str, message: str):
        """Extract and store patient information from conversation"""
        if speaker == "Patient":
            message_lower = message.lower()
            
            # Extract name patterns
            if not self.patient_info["name"]:
                import re
                name_patterns = [
                    r"(?:ich bin|mein name ist|ich heiße)\s+([A-ZÄÖÜ][a-zäöüß]+(?:\s+[A-ZÄÖÜ][a-zäöüß]+)*)",
                    r"^([A-ZÄÖÜ][a-zäöüß]+(?:\s+[A-ZÄÖÜ][a-zäöüß]+)*)$"  
                ]
                for pattern in name_patterns:
                    match = re.search(pattern, message, re.IGNORECASE)
                    if match:
                        self.patient_info["name"] = match.group(1)
                        break
            
            # Extract phone number
            if not self.patient_info["phone"]:
                phone_match = re.search(r'(\d{4,})', message)
                if phone_match:
                    self.patient_info["phone"] = phone_match.group(1)
            
            # Extract reason/symptoms
            if not self.patient_info["reason"]:
                reason_keywords = ["wegen", "grund", "problem", "schmerzen", "untersuchung", "termin für"]
                for keyword in reason_keywords:
                    if keyword in message_lower:
                        self.patient_info["reason"] = message
                        break
            
            # Extract date preferences
            date_keywords = ["montag", "dienstag", "mittwoch", "donnerstag", "freitag", "morgen", "übermorgen", "nächste"]
            if any(keyword in message_lower for keyword in date_keywords):
                self.patient_info["preferred_date"] = message
            
            # Extract time preferences
            time_patterns = [r'\d{1,2}:\d{2}', r'\d{1,2}\s*uhr', r'morgens', r'mittags', r'nachmittags', r'abends']
            if any(re.search(pattern, message_lower) for pattern in time_patterns):
                self.patient_info["preferred_time"] = message

    def display_full_transcript(self):
        """Display the complete conversation transcript"""
        if not self.conversation_transcript:
            print("📝 No transcript available")
            return
            
        print("\n" + "="*80)
        print("📝 FULL CONVERSATION TRANSCRIPT")
        print("="*80)
        for entry in self.conversation_transcript:
            speaker_emoji = "🗣️" if entry["speaker"] == "Patient" else "🤖"
            print(f"{speaker_emoji} [{entry['time']}] {entry['speaker']}: {entry['message']}")
        print("="*80)

    def set_participant(self, participant: rtc.RemoteParticipant):
        self.participant = participant

    def set_room_and_session(self, room: rtc.Room, session: AgentSession):
        self.room = room
        self.agent_session = session

    def add_to_transcript(self, speaker: str, message: str):
        if message is None:
            return
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = {
            "time": timestamp,
            "speaker": speaker,
            "message": message
        }
        self.conversation_transcript.append(entry)
        
        # Extract patient information for context
        self.extract_patient_info(speaker, message)
        
        # Update instructions with new context after each message
        self.update_instructions_with_context()
        
        # Only log to logger at debug level
        logger.debug(f"TRANSCRIPT - {speaker}: {message}")

    # Current time tool for German Berlin time
    @function_tool()
    async def get_current_time_german(
        self,
        ctx: RunContext
    ) -> str:
        """
        Get the current time in German Berlin timezone for context.
        Useful for scheduling appointments and providing time-sensitive information.
        
        Returns:
            str: Current date and time in German Berlin timezone
        """
        try:
            # Get Berlin timezone
            berlin_tz = pytz.timezone('Europe/Berlin')
            current_time = datetime.now(berlin_tz)
            
            # Format in German style
            formatted_time = current_time.strftime("%d.%m.%Y um %H:%M Uhr")
            day_name = current_time.strftime("%A")
            
            # German day names
            day_names = {
                'Monday': 'Montag', 'Tuesday': 'Dienstag', 'Wednesday': 'Mittwoch',
                'Thursday': 'Donnerstag', 'Friday': 'Freitag', 'Saturday': 'Samstag', 'Sunday': 'Sonntag'
            }
            
            german_day = day_names.get(day_name, day_name)
            
            return f"Heute ist {german_day}, {formatted_time} (Berlin Zeit)"
            
        except Exception as e:
            logger.error(f"Error getting current time: {e}")
            return "Entschuldigung, ich kann die aktuelle Zeit nicht abrufen."

    # Add conversation context tool
    @function_tool()
    async def get_conversation_summary(
        self,
        ctx: RunContext
    ) -> str:
        """
        Get a summary of the current conversation and patient information collected so far.
        Use this to understand what has already been discussed and what information is still needed.
        
        Returns:
            str: Summary of conversation and patient information
        """
        try:
            summary_parts = []
            
            # Patient information summary
            summary_parts.append("ERFASSTE PATIENTENINFORMATIONEN:")
            for key, value in self.patient_info.items():
                if value:
                    summary_parts.append(f"- {key}: {value}")
                else:
                    summary_parts.append(f"- {key}: NOCH NICHT ERFASST")
            
            # Recent conversation
            if self.conversation_transcript:
                summary_parts.append("\nLETZTE NACHRICHTEN:")
                recent = self.conversation_transcript[-5:]  # Last 5 messages
                for entry in recent:
                    summary_parts.append(f"- {entry['speaker']}: {entry['message']}")
            
            return "\n".join(summary_parts)
            
        except Exception as e:
            logger.error(f"Error getting conversation summary: {e}")
            return "Fehler beim Abrufen der Gesprächszusammenfassung."

    # End conversation tool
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
            str: Farewell message
        """
        try:
            logger.info(f"End conversation requested - Reason: {reason}")
            
            if self._call_ended:
                return "Auf Wiederhören!"
                
            self._call_ended = True
            
            # Clean shutdown - delete the room to properly end the call
            job_ctx = get_job_context()
            if job_ctx and job_ctx.room:
                await job_ctx.api.room.delete_room(
                    api.DeleteRoomRequest(room=job_ctx.room.name)
                )
                logger.info("Call ended successfully via room deletion")
            
            return "Vielen Dank für Ihren Anruf. Ich wünsche Ihnen gute Besserung und auf Wiederhören!"
            
        except Exception as e:
            logger.error(f"Error ending conversation: {e}")
            self._call_ended = True  # Ensure flag is set even on error
            return "Auf Wiederhören!"

def load_healthcare_config():
    """Load the English healthcare agent configuration from YAML"""
    config_path = "inbound_configs/healthcare_customer_care_en.yaml"
    if not os.path.exists(config_path):
        logger.error("healthcare_customer_care_en.yaml not found!")
        return None
    
    with open(config_path, "r", encoding="utf-8") as f:
        # Load YAML content, splitting on '---' to separate config from instructions
        content = f.read()
        parts = content.split('---', 2)  # Split into max 3 parts
        
        if len(parts) >= 2:
            # Parse the YAML configuration part
            yaml_config = yaml.safe_load(parts[1])
            
            # Extract instructions from the third part if it exists
            if len(parts) >= 3:
                instructions = parts[2].strip()
                yaml_config['instructions'] = instructions
            
            logger.info("English healthcare configuration loaded successfully")
            return yaml_config
        else:
            logger.error("Invalid YAML format in healthcare_customer_care_en.yaml")
            return None

    inbound_config_path = "inbound_configs/inbound_agents_config.json"
    if not os.path.exists(inbound_config_path):
        logger.error("inbound_agents_config.json not found!")
        return None
    
    with open(inbound_config_path, "r", encoding="utf-8") as f:
        inbound_config = json.load(f)
    
    healthcare_config = inbound_config.get("inbound_agents", {}).get("healthcare_customer_care")
    
    if not healthcare_config:
        logger.error("healthcare_customer_care config not found!")
        return None
    
    # Load instruction file
    instructions = healthcare_config.get("instructions", "")
    if instructions.endswith(".txt"):
        instruction_file_path = os.path.join("inbound_configs", instructions)
        if os.path.exists(instruction_file_path):
            with open(instruction_file_path, "r", encoding="utf-8") as f:
                healthcare_config["instructions"] = f.read()
            logger.info(f"Loaded instructions from {instruction_file_path}")
        else:
            logger.warning(f"Instruction file {instruction_file_path} not found")
    
    logger.info("Healthcare configuration loaded successfully")
    return healthcare_config

async def entrypoint(ctx: JobContext):
    logger.info("===== STARTING INBOUND HEALTHCARE AGENT =====")
    session_start_time = time.time()
    
    try:
        await ctx.connect()
        logger.info("Connected to LiveKit")
        logger.info(f"Room name: {ctx.room.name}")
        
        # Parse call metadata
        logger.debug(f"Raw job metadata: {ctx.job.metadata}")
        
        # Handle console mode (no metadata) vs real SIP calls
        if not ctx.job.metadata or ctx.job.metadata.strip() == "":
            logger.info("Console mode detected - using default metadata")
            dial_info = {
                "agent_name": "healthcare_customer_care_en",  # Changed from healthcare_customer_care
                "phone_number": "console_user",
                "call_type": "console_test"
            }
        else:
            try:
                dial_info = json.loads(ctx.job.metadata)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse metadata: {e}")
                logger.info("Using default console metadata")
                dial_info = {
                    "agent_name": "healthcare_customer_care_en",  
                    "phone_number": "console_user",
                    "call_type": "console_test"
                }
        
        logger.debug(f"Parsed metadata: {dial_info}")
        
        # Verify this is a healthcare call
        agent_name = dial_info.get("agent_name")
        if agent_name != "healthcare_customer_care_en":  
            logger.error(f"Wrong agent name: {agent_name}")
            ctx.shutdown()
            return
        
        # Load healthcare configuration
        agent_config = load_healthcare_config()
        if not agent_config:
            logger.error("Failed to load healthcare config")
            ctx.shutdown()
            return
        
        logger.info(f"Caller: {dial_info.get('phone_number', 'unknown')}")
        
        # Create MCP server for healthcare webhook
        mcp_server = MCPServerSse(
            params={"url": os.environ.get("MCP_IN_HEALTHCARE_WEBHOOK")},
            cache_tools_list=True,
            name="Healthcare MCP Server"
        )
        
        # Create healthcare agent instance using the existing MCP integration
        agent = await MCPToolsIntegration.create_agent_with_tools(
            agent_class=InboundHealthcareAgent,
            mcp_servers=[mcp_server],
            agent_kwargs={
                "agent_config": agent_config,
                "dial_info": dial_info
            }
        )
        
        logger.info(f"Created agent with {len(agent.tools)} tools")
        for i, tool in enumerate(agent.tools):
            tool_name = getattr(tool, 'name', f'tool_{i}')
            if hasattr(tool, '__name__'):
                tool_name = tool.__name__
            logger.debug(f"✅ Tool registered: {tool_name}")
        
        # Display console header for transcript
        print("\n" + "="*80)
        print("🎙️  HEALTHCARE INBOUND AGENT - LIVE TRANSCRIPT")
        print("="*80)
        print(f"📞 Caller: {dial_info.get('phone_number', 'unknown')}")
        print(f"🕐 Started: {datetime.now().strftime('%H:%M:%S')}")
        print("="*80 + "\n")
        
        # Create session with prewarmed models
        session = AgentSession(
            stt=ctx.proc.userdata['stt_client'],
            vad=ctx.proc.userdata['vad_model'],
            tts=ctx.proc.userdata['tts_client'],
            llm=ctx.proc.userdata['llm_model'],
        )
        
        session_creation_time = time.time() - session_start_time
        logger.debug(f"Session created in {session_creation_time:.2f}s")
        
        # FOR INBOUND: Wait for existing participant (caller is already connected)
        logger.debug("Waiting for inbound caller to connect...")
        participant = await ctx.wait_for_participant()
        agent.set_participant(participant)
        agent.set_room_and_session(ctx.room, session)
        logger.info(f"Caller connected! Identity: {participant.identity}")
        
        # Event handlers - must be set up BEFORE starting session
        @session.on("user_speech_committed")
        def on_user_speech(msg):
            agent.add_to_transcript("Patient", msg.text)
            print(f"\n🗣️  [{datetime.now().strftime('%H:%M:%S')}] PATIENT: {msg.text}")
            
        @session.on("agent_speech_committed") 
        def on_agent_speech(msg):
            agent.add_to_transcript("Emma", msg.text)
            print(f"🤖 [{datetime.now().strftime('%H:%M:%S')}] EMMA: {msg.text}")
            
        @session.on("function_calls_collected")
        def on_function_calls_collected(function_calls):
            logger.info(f"🔧 FUNCTION CALLS: {len(function_calls)} calls collected")
            for call in function_calls:
                logger.info(f"🔧 Calling: {call.tool_call.function.name} with args: {call.tool_call.function.arguments}")
                # Provide user feedback for tool usage
                print(f"🔧 [{datetime.now().strftime('%H:%M:%S')}] TOOL: Using {call.tool_call.function.name}")
                
        @session.on("function_calls_finished")
        def on_function_calls_finished(function_calls):
            logger.info(f"✅ FUNCTION CALLS FINISHED: {len(function_calls)} calls completed")
            for call in function_calls:
                if call.result:
                    logger.debug(f"✅ {call.tool_call.function.name} result: {call.result[:100]}...")
                    print(f"✅ [{datetime.now().strftime('%H:%M:%S')}] RESULT: {call.tool_call.function.name} completed")
        
        @session.on("error")
        def on_error(error):
            logger.error(f"Session error: {error}")
            print(f"❌ [{datetime.now().strftime('%H:%M:%S')}] ERROR: {error}")
        
        # Start session as async task (like outbound agent)
        logger.debug("Starting agent session...")
        session_task = asyncio.create_task(session.start(agent=agent, room=ctx.room))
        
        # Give session a moment to initialize
        await asyncio.sleep(0.5)
        logger.debug("Session started successfully!")
        
        # Send German healthcare greeting
        greeting = agent_config.get("greeting", "Guten Tag, mein Name ist Emma. Ich helfe Ihnen gerne bei der Terminvereinbarung und medizinischen Fragen. Ich kann Termine direkt für Sie buchen und habe Zugriff auf aktuelle Zeitinformationen.")
        logger.debug(f"Sending greeting: '{greeting}'")
        greeting_speech = await session.say(greeting)
        agent.add_to_transcript("Emma", greeting)
        
        if greeting_speech:
            await greeting_speech.wait_for_playout()
        
        logger.info("Healthcare agent is now live and ready!")
        logger.debug("Agent session is active and handling calls")
        
        # Wait for the session task to complete (when call ends)
        try:
            # Keep the session running until explicitly ended
            while not agent._call_ended:
                await asyncio.sleep(1.0)
                
            logger.info("Call ended by agent tool")
        except asyncio.CancelledError:
            logger.info("Session was cancelled")
        except Exception as e:
            logger.error(f"Session task error: {e}")
        finally:
            # Cancel the session task
            if not session_task.done():
                session_task.cancel()
                try:
                    await session_task
                except asyncio.CancelledError:
                    pass
        
        logger.info("Call completed naturally")
        
        # Display call summary
        call_duration = datetime.now() - agent.call_start_time
        print("\n" + "="*80)
        print("📊 CALL SUMMARY")
        print("="*80)
        print(f"📞 Caller: {dial_info.get('phone_number', 'unknown')}")
        print(f"⏱️  Duration: {call_duration}")
        print(f"💬 Messages: {len(agent.conversation_transcript)}")
        print(f"🕐 Ended: {datetime.now().strftime('%H:%M:%S')}")
        print("="*80)
        
        # Display patient info collected
        print("\n📋 PATIENT INFORMATION COLLECTED:")
        for key, value in agent.patient_info.items():
            status = "✅" if value else "❌"
            print(f"{status} {key}: {value or 'Not collected'}")
        
        # Display full transcript
        agent.display_full_transcript()
        
    except Exception as e:
        logger.error(f"Entrypoint error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        logger.info("===== INBOUND HEALTHCARE AGENT STOPPED =====")

def optimized_load_fnc():
    """Non-blocking load function that monitors both CPU and memory"""
    cpu_load = psutil.cpu_percent(interval=None) / 100.0
    memory_load = psutil.virtual_memory().percent / 100.0
    return max(cpu_load, memory_load)

if __name__ == "__main__":
    print("Healthcare Inbound Agent Worker Started")
    options = WorkerOptions(
        entrypoint_fnc=entrypoint,
        agent_name="inbound-healthcare-agent_en",
        prewarm_fnc=prewarm,
        request_fnc=handle_job_request,
        num_idle_processes=4,  # 4 concurrent inbound calls
        load_fnc=optimized_load_fnc,
        load_threshold=0.60,
        drain_timeout=30,
    )
    cli.run_app(options)