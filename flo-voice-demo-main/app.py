from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ValidationError
import os
import json
import logging
from livekit import api
from dotenv import load_dotenv
from starlette.middleware.sessions import SessionMiddleware
from fastapi import Depends
import yaml
from pathlib import Path
import uuid
from datetime import datetime

# Load environment variables
load_dotenv()

# Enhanced logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/api.log')
    ]
)
logger = logging.getLogger("fastapi-app")

# --- FastAPI App ---
app = FastAPI(title="Voice Agent API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", "change_this_secret"),
    session_cookie="session",
)

# Ensure directories exist
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
os.makedirs("logs", exist_ok=True)
os.makedirs("logs/calls", exist_ok=True)
os.makedirs("logs/transcripts", exist_ok=True)
os.makedirs("logs/metrics", exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def root_index():
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse(status_code=404, content={"error": "index.html not found"})

class DispatchRequest(BaseModel):
    room_name: str
    agent_name: str
    phone_number: str
    additional_context: dict = {}

def load_yaml_config(file_path: str) -> dict:
    """Load YAML configuration with front matter and markdown body"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                yaml_content = parts[1].strip()
                markdown_content = parts[2].strip()
                config = yaml.safe_load(yaml_content)
                if config is None:
                    config = {}
                config['instructions'] = markdown_content
                return config
        
        return yaml.safe_load(content) or {}
        
    except Exception as e:
        logger.error(f"❌ Error loading YAML config {file_path}: {e}")
        return {}

def load_all_agent_configs():
    """Load agent configurations - SIMPLIFIED to only use 'name' field"""
    configs = {}
    
    outbound_configs_dir = Path("outbound_configs")
    if outbound_configs_dir.exists():
        for yaml_file in outbound_configs_dir.glob("*.yaml"):
            if yaml_file.name.startswith('_'):  # Skip template files
                continue
            
            config = load_yaml_config(str(yaml_file))
            if config and 'name' in config:
                # SIMPLIFIED: Only use the 'name' field as the key
                agent_name = config['name']
                configs[agent_name] = config
                logger.info(f"✅ Loaded agent config: {agent_name}")
            else:
                logger.warning(f"⚠️  Skipping {yaml_file.name} - missing 'name' field")
    
    # Fallback to JSON if no YAML configs found
    if not configs:
        try:
            with open("agents_config.json", "r", encoding="utf-8") as f:
                json_config = json.load(f)
            configs = json_config.get("agents", {})
            logger.info("📄 Loaded fallback JSON configuration")
        except FileNotFoundError:
            logger.error("❌ No configuration files found")
    
    logger.info(f"📋 Total agent configs loaded: {len(configs)}")
    return configs

@app.post("/dispatch")
async def create_agent_dispatch(data: DispatchRequest):
    """Create agent dispatch with enhanced logging and validation"""
    try:
        # Load agent configurations
        agents = load_all_agent_configs()
        
        # SIMPLIFIED: Direct lookup by name only
        agent_cfg = agents.get(data.agent_name)
        
        if not agent_cfg:
            available_agents = list(agents.keys())[:10]  # Show first 10
            logger.error(f"❌ Agent '{data.agent_name}' not found. Available: {available_agents}")
            raise HTTPException(
                status_code=400, 
                detail=f"Agent '{data.agent_name}' not found. Available agents: {available_agents}"
            )
        
        # Extract configuration
        greeting = agent_cfg.get("greeting", "Hello, welcome to the voice agent.")
        instructions = agent_cfg.get("instructions", "You are a helpful agent.")
        
        # Validate environment variables
        required_env_vars = ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"]
        missing_vars = [var for var in required_env_vars if not os.getenv(var)]
        if missing_vars:
            logger.error(f"❌ Missing environment variables: {missing_vars}")
            raise HTTPException(status_code=500, detail=f"Missing environment variables: {missing_vars}")
        
        # Create comprehensive metadata
        call_id = f"call_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        metadata = {
            "phone_number": data.phone_number,
            "agent_name": data.agent_name,
            "agent_config_name": agent_cfg.get("name", data.agent_name),
            "greeting": greeting,
            "instructions": instructions,
            "dispatch_time": datetime.now().isoformat(),
            "room_name": data.room_name,
            "call_id": call_id,
            "additional_context": data.additional_context,
            "language": agent_cfg.get("language", "Unknown"),
            "timeouts": agent_cfg.get("timeouts", {})
        }
        
        metadata_json = json.dumps(metadata, ensure_ascii=False)
        logger.info(f"🚀 Dispatching call: {call_id} for agent: {data.agent_name}")
        
        # LiveKit API dispatch
        lkapi = api.LiveKitAPI(
            url=os.getenv("LIVEKIT_URL"),
            api_key=os.getenv("LIVEKIT_API_KEY"),
            api_secret=os.getenv("LIVEKIT_API_SECRET")
        )
        
        await lkapi.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name="yaml-configured-agent",
                room=data.room_name,
                metadata=metadata_json,
            )
        )
        
        await lkapi.aclose()
        logger.info(f"✅ Agent dispatch successful: {call_id}")
        
        return {
            "status": "success",
            "message": "Agent dispatch created successfully",
            "dispatch_room": data.room_name,
            "call_id": call_id,
            "agent_config": agent_cfg.get("name", data.agent_name),
            "language": agent_cfg.get("language", "Unknown")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Dispatch error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/call")
async def api_call_proxy(data: dict = Body(...)):
    """API call proxy with enhanced validation"""
    try:
        # Transform legacy field names
        if "agent_type" in data:
            data["agent_name"] = data.pop("agent_type")
        
        # Filter and validate
        filtered_data = {k: v for k, v in data.items() if k in {"room_name", "agent_name", "phone_number", "additional_context"}}
        
        # Add defaults
        if "room_name" not in filtered_data:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filtered_data["room_name"] = f"call-{filtered_data.get('phone_number', 'unknown')}-{timestamp}"
        
        if "additional_context" not in filtered_data:
            filtered_data["additional_context"] = {}
        
        # Validate request
        req = DispatchRequest(**filtered_data)
        return await create_agent_dispatch(req)
        
    except ValidationError as e:
        logger.error(f"❌ Validation error: {e}")
        raise HTTPException(status_code=400, detail={"message": "Invalid request", "errors": e.errors()})

def require_login(request: Request):
    """Check if user is authenticated"""
    if not request.session.get("user_authenticated"):
        raise HTTPException(status_code=401, detail="Not authenticated")

@app.post("/api/login")
def api_login(request: Request, data: dict = Body(...)):
    """User authentication"""
    username = data.get("username")
    password = data.get("password")
    # env_user = os.getenv("UI_USER_NAME")
    # env_pass = os.getenv("UI_PASSWORD")

    env_user ="admin"
    env_pass = "admin"
    
    
    if not env_user or not env_pass:
        return JSONResponse(status_code=500, content={"detail": "Authentication not configured"})
    
    if username == env_user and password == env_pass:
        request.session["user_authenticated"] = True
        logger.info(f"✅ User logged in: {username}")
        return {"detail": "Login successful"}
    
    logger.warning(f"⚠️  Failed login attempt: {username}")
    return JSONResponse(status_code=401, content={"detail": "Invalid credentials"})

@app.post("/api/logout")
def logout(request: Request):
    """User logout"""
    request.session.clear()
    return {"detail": "Logged out"}

@app.get("/agents")
async def get_agents(request: Request):
    """Get all available agents"""
    require_login(request)
    try:
        configs = load_all_agent_configs()
        
        # Transform for UI with additional metadata
        formatted_configs = {}
        for name, config in configs.items():
            formatted_configs[name] = {
                **config,
                "display_name": config.get('name', name),
                "language": config.get('language', 'Unknown'),
                "description": config.get('description', 'No description available'),
                "timeouts": config.get('timeouts', {}),
            }
        
        return JSONResponse(content=formatted_configs)
        
    except Exception as e:
        logger.error(f"❌ Error loading agents: {e}")
        raise HTTPException(status_code=500, detail="Error loading agent configuration")

@app.get("/api/agents")
async def get_agents_api(request: Request):
    """API endpoint for agents list"""
    return await get_agents(request)

@app.get("/health")
async def health_check():
    """Enhanced health check with detailed status"""
    try:
        outbound_configs_dir = Path("outbound_configs")
        config_exists = outbound_configs_dir.exists() and any(outbound_configs_dir.glob("*.yaml"))
        
        required_env_vars = ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"]
        env_vars_present = all(os.getenv(var) for var in required_env_vars)
        
        try:
            configs = load_all_agent_configs()
            config_count = len(configs)
            config_details = [{"name": cfg.get('name'), "language": cfg.get('language')} for cfg in configs.values()]
        except Exception:
            config_count = 0
            config_details = []
        
        # Check directories
        directories_ok = all(os.path.exists(d) for d in ["logs", "logs/calls", "logs/transcripts", "logs/metrics"])
        
        status = "healthy" if all([config_exists, env_vars_present, config_count > 0, directories_ok]) else "degraded"
        
        return {
            "status": status,
            "service": "voice-agents-api",
            "version": "2.0.0",
            "config_directory": config_exists,
            "environment_variables": env_vars_present,
            "agent_configs_loaded": config_count,
            "agent_details": config_details,
            "directories_ready": directories_ok,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        return JSONResponse(
            status_code=500,
            content={"status": "unhealthy", "error": str(e)}
        )

@app.get("/api/transcripts")
async def get_transcripts(request: Request, limit: int = 20):
    """Get recent call transcripts with enhanced metadata"""
    require_login(request)
    try:
        transcripts_dir = Path("logs/transcripts")
        if not transcripts_dir.exists():
            return {"transcripts": []}
        
        transcript_files = sorted(
            transcripts_dir.glob("*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )[:limit]
        
        transcripts = []
        for file_path in transcript_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    transcript_data = json.load(f)
                    
                transcripts.append({
                    "filename": file_path.name,
                    "call_id": transcript_data.get("call_id"),
                    "phone_number": transcript_data.get("phone_number"),
                    "agent_name": transcript_data.get("agent_name"),
                    "call_start": transcript_data.get("call_start"),
                    "duration_minutes": transcript_data.get("call_duration_minutes", 0),
                    "total_exchanges": transcript_data.get("total_exchanges", 0),
                    "user_words": transcript_data.get("total_user_words", 0),
                    "agent_words": transcript_data.get("total_agent_words", 0),
                    "tools_used": len(transcript_data.get("tools_used", [])),
                    "captured_info": transcript_data.get("captured_information", {})
                })
                
            except Exception as e:
                logger.error(f"❌ Error reading transcript {file_path}: {e}")
                continue
        
        return {"transcripts": transcripts}
        
    except Exception as e:
        logger.error(f"❌ Error getting transcripts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/transcripts/{call_id}")
async def get_transcript_detail(request: Request, call_id: str):
    """Get full transcript details for a specific call"""
    require_login(request)
    try:
        transcripts_dir = Path("logs/transcripts")
        
        for file_path in transcripts_dir.glob("*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    transcript_data = json.load(f)
                    if transcript_data.get("call_id") == call_id:
                        return transcript_data
            except Exception as e:
                logger.error(f"❌ Error reading transcript {file_path}: {e}")
                continue
        
        raise HTTPException(status_code=404, detail="Transcript not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error getting transcript detail: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/metrics")
async def get_metrics(request: Request, limit: int = 20):
    """Get call metrics summary"""
    require_login(request)
    try:
        metrics_dir = Path("logs/metrics")
        if not metrics_dir.exists():
            return {"metrics": []}
        
        metric_files = sorted(
            metrics_dir.glob("*.json"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )[:limit]
        
        metrics = []
        for file_path in metric_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    metric_data = json.load(f)
                    metrics.append(metric_data)
            except Exception as e:
                logger.error(f"❌ Error reading metrics {file_path}: {e}")
                continue
        
        return {"metrics": metrics}
        
    except Exception as e:
        logger.error(f"❌ Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.on_event("startup")
async def startup_event():
    """Enhanced startup checks"""
    logger.info("🚀 FastAPI application starting up...")
    
    # Check configuration directory
    outbound_configs_dir = Path("outbound_configs")
    if not outbound_configs_dir.exists():
        logger.error(f"❌ Critical directory missing: {outbound_configs_dir}")
    else:
        yaml_files = list(outbound_configs_dir.glob("*.yaml"))
        if not yaml_files:
            logger.error("❌ No YAML configuration files found")
        else:
            logger.info(f"✅ Found {len(yaml_files)} YAML configuration files")
    
    # Verify environment variables
    required_vars = ["LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        logger.error(f"❌ Missing environment variables: {missing_vars}")
    else:
        logger.info("✅ All required environment variables present")
    
    # Test agent loading
    try:
        configs = load_all_agent_configs()
        logger.info(f"✅ Successfully loaded {len(configs)} agent configurations")
    except Exception as e:
        logger.error(f"❌ Failed to load agent configurations: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown"""
    logger.info("🛑 FastAPI application shutting down...")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Enhanced Voice Agent API")
    print("📋 Features:")
    print("   ✅ Simplified agent loading (name-based only)")
    print("   ✅ Enhanced logging and metrics")
    print("   ✅ Real-time transcript monitoring")
    print("   ✅ Comprehensive health checks")
    print("="*50)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")