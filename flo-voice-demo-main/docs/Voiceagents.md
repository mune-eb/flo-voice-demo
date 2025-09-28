# Voice Agents System - Complete Documentation

## 1. Overview & Introduction

### System Purpose and Capabilities

The Voice Agents System is a sophisticated, cloud-native conversational AI platform designed to handle both inbound and outbound voice communications with intelligent automation. Built for enterprise-scale operations, the system provides:

**Core Capabilities:**
- **Intelligent Voice Conversations**: Natural language processing with real-time speech-to-text and text-to-speech conversion
- **Dual-Direction Communication**: Support for both inbound customer service and outbound lead qualification calls
- **Multi-Language Support**: German and English language agents with localized configurations
- **Dynamic Agent Configuration**: YAML-based agent personalities and behaviors that can be modified without code changes
- **Real-Time Tool Integration**: MCP (Model Context Protocol) enables agents to execute live actions during calls
- **Comprehensive Call Management**: Full transcript recording, metrics tracking, and automated follow-up workflows
- **Enterprise Integration**: RESTful APIs for CRM integration and automated call dispatching

**Business Applications:**
- **Healthcare Customer Care**: Specialized inbound agents for patient appointment scheduling and information collection
- **Lead Qualification**: Outbound agents for energy savings, IT services, and real estate lead qualification
- **Automated Follow-up**: Integration with N8N workflows for during and post-call automation and data synchronization
- **Multi-Channel Support**: Web UI for demonstrations and API endpoints for production integrations

### High-Level Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           VOICE AGENTS SYSTEM ARCHITECTURE                     │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │   INBOUND CALLS │    │  CORE PLATFORM  │    │  OUTBOUND CALLS │            │
│  │                 │    │                 │    │                 │            │
│  │ German Number   │    │   FastAPI Web   │◀───│  Demo Web UI    │            │
│  │ +49XXXXXXXXX    │    │   Application   │    │  (Port 8002)    │            │
│  │                 │    │   (Port 8000)   │    │                 │            │
│  │ US Number       │    │                 │    │  Production API │            │
│  │ +1XXXXXXXXXX    │    │  /dispatch      │◀───│  Integration    │            │
│  │                 │    │  /api/call      │    │                 │            │
│  └─────────────────┘    │  /health        │    └─────────────────┘            │
│           │             │  /api/*         │             │                     │
│           │             └─────────────────┘             │                     │
│           │                       │                     │                     │
│           ▼                       ▼                      ▼                     │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │ SIP Inbound     │    │  LiveKit Cloud  │    │ SIP Outbound    │            │
│  │ Trunk + Rules   │────▶│  Rooms &        │◀───│ Trunk + Dialing │            │
│  │                 │    │  Participants   │    │                 │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│           │                       │                      │                     │
│           ▼                       ▼                      ▼                     │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐            │
│  │ Healthcare      │    │ MCP Integration │    │ Qualification   │            │
│  │ Agents (DE/EN)  │────▶│ (Tool Execution)│◀───│ Agents (YAML)   │            │
│  │ JSON Config     │    │ ↕ N8N Webhooks  │    │ Multi-Language  │            │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘            │
│                                   │                                            │
│                                   ▼                                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │Azure STT/TTS│  │Azure OpenAI │  │Google Sheets│  │  Cartesia   │          │
│  │   Services  │  │   Service   │  │   Calendar  │  │    TTS      │          │
│  │ (GDPR Safe) │  │ (GDPR Safe) │  │   Gmail     │  │ (Alternative)│          │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘          │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### Key Technologies and Infrastructure

#### Core Communication Stack
- **[LiveKit Cloud](https://livekit.io/)**: Real-time communication platform providing WebRTC infrastructure, SIP trunking, and AI agent orchestration
- **[Twilio](https://www.twilio.com/)**: Telephony platform managing phone numbers, call routing, and PSTN connectivity
- **[FastAPI](https://fastapi.tiangolo.com/)**: Modern Python web framework providing RESTful APIs and web interface
- **Docker**: Containerized deployment ensuring consistent environments across development and production

#### AI and Speech Processing
- **[Azure Speech Services](https://azure.microsoft.com/en-us/products/ai-services/speech-to-text)**: 
  - **Speech-to-Text (STT)**: Real-time audio transcription with German and English language support
  - **Text-to-Speech (TTS)**: Natural voice synthesis with multiple voice options
  - **GDPR Compliance**: EU-based processing for data protection requirements
- **[Azure OpenAI Service](https://azure.microsoft.com/en-us/products/ai-services/openai-service)**: 
  - **GPT-4 Models**: Advanced language understanding and generation
  - **GDPR Compliance**: European data residency and privacy protection
- **[Cartesia TTS](https://cartesia.ai/)**: Alternative text-to-speech service for enhanced voice quality and variety
- **[Silero VAD](https://github.com/snakers4/silero-vad)**: Voice Activity Detection for natural conversation flow and turn management

#### Integration and Automation
- **[MCP (Model Context Protocol)](https://modelcontextprotocol.io/)**: Dynamic tool calling framework enabling real-time actions during conversations
- **[N8N](https://n8n.io/)**: Workflow automation platform for post-call processing and data synchronization
- **[Google Workspace APIs](https://developers.google.com/workspace)**:
  - **Google Sheets**: Data storage
  - **Google Calendar**: Appointment scheduling and availability checking
  - **Gmail**: Automated emails and notifications

#### Infrastructure and Deployment
- **[Hetzner Cloud](https://www.hetzner.com/cloud)**: European cloud hosting (CPX31 server)
- **[Coolify](https://coolify.io/)**: Self-hosted platform for application deployment and management
- **PostgreSQL**: Database for N8N workflows and application data
- **Redis**: Caching and session management
- **Traefik**: Reverse proxy and SSL termination

#### Security and Compliance
- **GDPR Compliance**: All AI services use EU-based processing
- **SSH Key Authentication**: Secure server access
- **HTTPS Enforcement**: Encrypted web communications
- **Firewall Configuration**: Specific port access controls
- **Session Management**: Secure user authentication and authorization

### System Architecture Principles

#### Scalability and Modularity
- **Microservices Architecture**: Separate containers for inbound, outbound, and web services
- **Configuration-Driven Agents**: YAML and JSON configurations enable rapid agent deployment without code changes
- **Horizontal Scaling**: Docker containers can be scaled independently based on call volume

#### Reliability and Monitoring
- **Health Check Endpoints**: system status monitoring
- **Transcript Logging**: Complete conversation transcription for quality assurance
- **Metrics Collection**: Call duration, and performance tracking
- **Error Handling**: Graceful degradation and automatic recovery mechanisms

#### Integration Flexibility
- **RESTful APIs**: Standard HTTP endpoints for external system integration
- **Webhook Support**: Real-time notifications for call events and completions
- **MCP Protocol**: Extensible tool framework for custom business logic
- **Multi-Channel Access**: Web UI for demos, APIs for production integrations


## 2. Quick Start Guide

### Prerequisites and Dependencies

#### System Requirements
- **Operating System**: Linux, macOS, or Windows with Docker support
- **Python**: Version 3.12 or higher
- **Docker**: Latest version with Docker Compose
- **Memory**: Minimum 4GB RAM (8GB recommended for production)
- **Network**: Stable internet connection for cloud services

#### Required Cloud Services
Before installation, you'll need accounts and API keys for:

1. **LiveKit Cloud** ([livekit.io](https://livekit.io/))
   - Create a project and obtain API credentials
   - Set up SIP trunks for inbound/outbound calling

2. **Azure Services** ([azure.microsoft.com](https://azure.microsoft.com/))
   - **Azure Speech Services**: For STT/TTS processing
   - **Azure OpenAI Service**: For LLM
   - Ensure GDPR-compliant EU regions are selected

3. **Google Workspace** (Optional - for MCP integrations)
   - Google Sheets API access
   - Google Calendar API access
   - Service account credentials

4. **Cartesia** (Optional - alternative TTS)
   - API key for enhanced voice synthesis

#### Python Dependencies
The system requires these key packages (see `requirements.txt`):
```plaintext
livekit>=1.0
livekit-agents[silero,turn-detector]~=1.0
livekit-plugins-azure
azure-cognitiveservices-speech
openai>=1.0.0
livekit-plugins-google
livekit-agents[cartesia]~=1.0
fastapi
uvicorn[standard]
mcp
psutil
pytz
```

### Installation Steps

#### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd flo-voice-demo
```

#### Step 2: Environment Configuration
1. **Copy the environment template:**
```bash
cp .env.example .env
```

2. **Configure your `.env` file with the following required variables:**
```bash
# LiveKit Configuration
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret

# Azure Speech Services
AZURE_SPEECH_KEY=your_speech_key
AZURE_SPEECH_REGION=westeurope

# Azure OpenAI (GDPR Compliant)
AZURE_OPENAI_API_KEY=your_openai_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1-mini
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# SIP Trunk Configuration
SIP_OUTBOUND_TRUNK_ID=your_outbound_trunk_id
SIP_INBOUND_TRUNK_ID=your_inbound_trunk_id
SIP_EN_INBOUND_TRUNK_ID=your_english_inbound_trunk_id

# Optional: Enhanced Services
GOOGLE_CREDENTIALS_JSON=path/to/service-account.json
CARTESIA_API_KEY=your_cartesia_key

# MCP Webhook URLs (for N8N integration)
MCP_IN_HEALTHCARE_WEBHOOK=https://your-n8n.domain/webhook/healthcare
MCP_OUT_REALESTATE_WEBHOOK=https://your-n8n.domain/webhook/realestate
MCP_OUT_ITQUALIFICATION_WEBHOOK=https://your-n8n.domain/webhook/it
MCP_OUT_ENERGY_WEBHOOK=https://your-n8n.domain/webhook/energy
```

#### Step 3: Docker Deployment (Recommended)
1. **Build and start all services:**
```bash
docker-compose up -d
```

2. **Verify services are running:**
```bash
docker-compose ps
```

You should see these containers:
- `voice-agent-outbound`: Outbound call handler
- `voice-agent-inbound`: German healthcare agent
- `voice-agent-inbound-en`: English healthcare agent
- `voice-agent-web`: Web UI and API server

#### Step 4: Alternative Local Development Setup
For development without Docker:

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Create log directories:**
```bash
mkdir -p logs/calls logs/transcripts logs/metrics
mkdir -p static
```

3. **Start services in separate terminals:**

**Terminal 1 - Web API/UI:**
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Outbound Agent:**
```bash
python outbound_agent.py start
```

**Terminal 3 - German Inbound Agent:**
```bash
python inbound_agent.py
```

**Terminal 4 - English Inbound Agent:**
```bash
python inbound_en_agent.py
```

### Basic Configuration

#### Agent Configuration Files
The system uses YAML configuration files for easy agent customization:

**Outbound Agents** (`outbound_configs/`):
- `energy-savings-qualification-agent.yaml`: English energy qualification
- `energie-qualifizierungsagentin.yaml`: German energy qualification
- `it-qualification-agent.yaml`: English IT qualification
- `real-estate-lead-qualification-agent.yaml`: English real estate

**Inbound Agents** (`inbound_configs/`):
- `healthcare_customer_care_en.yaml`: English healthcare configuration
- `inbound_agents_config.json`: Agent routing configuration

#### Basic Agent Configuration Structure
```yaml
id: "energy-savings-agent"
name: "Emma - Energy Savings Qualification Agent"
language: "en-US"
greeting: "Hello! I'm Emma from Energy Solutions..."
models:
  stt:
    provider: "azure"
    language: "en-US"
  tts:
    provider: "cartesia"
    voice: "sonic-2"
  llm:
    provider: "openai"
    model: "gpt-4.1-mini"
instructions: |
  You are Emma, a friendly energy savings qualification agent...
tools:
  - current_date_time
  - end_conversation
```

#### Health Check Configuration
Verify your setup by checking the health endpoint:
```bash
curl http://localhost:8000/health
```

Successful response includes:
- Environment variables status
- Agent configurations loaded
- Directory structure verified
- Service connectivity confirmed

### Running Your First Agent

#### Option 1: Web UI Demo (Recommended for Testing)
1. **Access the Web Interface:**
   - Open your browser to `http://localhost:8000`
   - You'll see the Voice Agent Demo interface

2. **Authenticate (if configured):**
   - Enter credentials if `UI_USER_NAME` and `UI_PASSWORD` are set
   - Otherwise, you'll have direct access

3. **Make Your First Outbound Call:**
   - Select an agent type (e.g., "Energy Savings Qualification Agent")
   - Enter a test phone number
   - Click "Start Call"
   - Monitor the call progress in real-time

4. **Review Call Results:**
   - Check `logs/transcripts/` for conversation records
   - View `logs/calls/` for session details
   - Monitor metrics in `logs/metrics/`

#### Option 2: API Integration (Production)
1. **Authenticate with the API:**
```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

2. **List Available Agents:**
```bash
curl -X GET http://localhost:8000/api/agents \
  -H "Cookie: session=your_session_cookie"
```

3. **Dispatch an Outbound Call:**
```bash
curl -X POST http://localhost:8000/dispatch \
  -H "Content-Type: application/json" \
  -H "Cookie: session=your_session_cookie" \
  -d '{
    "agent_name": "energy-savings-qualification-agent",
    "phone_number": "+1234567890",
    "caller_name": "Test Caller"
  }'
```

#### Option 3: Inbound Call Testing
1. **Configure SIP Trunks in LiveKit:**
   - Set up inbound SIP trunk with your phone provider
   - Configure dispatch rules to route calls to appropriate agents

2. **Test Inbound Calls:**
   - Call your configured German number → Routes to German healthcare agent
   - Call your configured English number → Routes to English healthcare agent

3. **Monitor Inbound Call Handling:**
   - Check agent logs for call reception
   - Verify transcript generation
   - Confirm MCP webhook execution

#### Verification Steps
1. **Check Service Status:**
```bash
# Docker deployment
docker-compose logs -f

# Local development
tail -f logs/system/*.log
```

2. **Verify Agent Registration:**
```bash
curl http://localhost:8000/health | jq '.agent_configs'
```

3. **Test MCP Integration:**
   - Verify webhook URLs are accessible
   - Check N8N workflow triggers
   - Monitor external system integrations

#### Troubleshooting First Run
**Common Issues:**
- **"Agent not found"**: Check YAML configuration files in `outbound_configs/`
- **"LiveKit connection failed"**: Verify `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and `LIVEKIT_API_SECRET`
- **"Azure services unavailable"**: Confirm Azure credentials and region settings
- **"SIP trunk not configured"**: Ensure SIP trunk IDs are correctly set in LiveKit

**Debug Commands:**
```bash
# Check environment variables
docker-compose exec agent-outbound env | grep -E "(LIVEKIT|AZURE|SIP)"

# View real-time logs
docker-compose logs -f agent-outbound

# Test health endpoint
curl -v http://localhost:8000/health
```

Once your first agent is running successfully, you can proceed to customize agent configurations, integrate with external systems, and scale your deployment based on call volume requirements.


## 3. Server Infrastructure

### Hetzner Cloud Server
- **Plan**: CPX31
- **Provider**: [Hetzner Cloud](https://www.hetzner.com/cloud)
- **Management**: Linked to Robert's phone number and email

### Access Requirements
- **SSH Key**: Required for server login
- **Alternative Access**: Coolify localhost interface
- **Contact**: Robert (has admin access and can add SSH keys to hetzner server)
- **Credentials Location**: Check credentials channel for hetzner account access

### Server Security Configuration

#### Firewall Rules (iptables)
The server has specific firewall rules configured for different services:

**Core Infrastructure Ports:**
- **Port 22**: SSH access (TCP/UDP)
- **Port 80**: HTTP traffic (TCP/UDP)
- **Port 443**: HTTPS traffic (TCP/UDP)

**Application-Specific Ports:**
- **Port 8000**: Coolify dashboard access (TCP/UDP)
- **Port 8002**: Voice agent web UI (TCP)

**Coolify Infrastructure Ports:**
- **Port 6001, 6002**: Coolify realtime services (TCP)
- **Port 7882, 7883**: Additional application ports (TCP)

**Voice/Media Ports:**
- **Port 5062**: SIP signaling (TCP)
- **UDP Ports 50200-50300**: RTP media streams for voice calls
- **UDP Ports 20000-20100**: Additional media stream range

#### Security Considerations
- All ports are open to 0.0.0.0/0 (public access)
- SSH key authentication required (no password login)
- HTTPS enforced for web interfaces
- Regular security updates should be applied

---

## 4. Coolify Platform Management

### Overview
Coolify is our self-hosted platform for managing server resources and deployments.

### Access Information
- **URL**: [https://coolify.a-impact.io/](https://coolify.a-impact.io/)
- **Credentials**: Available in credentials channel
- **Documentation**: [Coolify Official Docs](https://coolify.io/docs)

### Currently Hosted Resources
1. **Self-hosted N8N with PostgreSQL**
   - Automation workflows platform
   - Connected to PostgreSQL database
   
2. **Voice Agents System**
   - Web UI interface
   - Inbound call handlers
   - Outbound call agents

### Key Operations
- **Deployment Management**: Automatic deployment from GitHub (every push triggers deployment)
- **Resource Monitoring**: Check application health and logs
- **Environment Variables**: Manage sensitive configuration through Coolify
- **Database Management**: PostgreSQL instance administration

### Current Docker Containers
Based on running containers:
- **coolify**: Main Coolify application (port 8000)
- **coolify-realtime**: Real-time updates (ports 6001-6002)
- **coolify-proxy**: Traefik reverse proxy (ports 80, 443, 8080)
- **coolify-db**: PostgreSQL database for Coolify
- **coolify-redis**: Redis cache
- **Voice Agent Web UI**: Management interface (port 8002)
- **Voice Agent Inbound**: Handles incoming calls
- **Voice Agent Outbound**: Handles outgoing calls
- **N8N**: Automation platform
- **PostgreSQL**: N8N database

### Deployment Workflow
- **Automatic**: Every push to main branch triggers deployment
- **No Manual Backups**: Currently no server-side backup procedures in place
- **GitHub Integration**: Direct deployment from repository through coolify's github APPs

---

## 5. N8N Automation Platform

### Platform Access
- **URL**: [https://n8n.a-impact.io](https://n8n.a-impact.io)
- **Official Documentation**: [N8N Docs](https://docs.n8n.io/)

### Purpose & Functionality
- **Primary Use**: Workflow automation management
- **Secondary Use**: Tool definition for voice agents and automations for initiating calls and collecting summaries
- **Database**: PostgreSQL (managed through Coolify)

### Backup 
- **Workflow Backups**: JSON files backed up to `n8n-WF-backups` repository (secondary backup away from PostgreSQL on server)
- **Database Backups**: PostgreSQL backups available (workflows and credentials backed up)
- **Repository**: Primary workflows stored in PostgreSQL, secondary backups in dedicated `n8n-WF-backups` GitHub repository

### Key Responsibilities
- Design and maintain automation workflows
- Define tools and integrations for voice agents
- Manage data flow between different services
- Configure N8Ns MCP (Model Context Protocol) integration

### Critical Workflows to Monitor
- Voice agent tool definitions
- Data synchronization processes

---

## 6. System Architecture

### Core Components Overview

The Voice Agents System follows a microservices architecture with clear separation of concerns, enabling scalable and maintainable voice communication solutions.

#### Primary Components

**1. FastAPI Web Application (`app.py`)**
- **Role**: Central orchestration hub and user interface
- **Responsibilities**: 
  - Serves web UI for call management
  - Provides RESTful APIs for external integrations
  - Handles user authentication and session management
  - Manages agent configuration loading and validation
  - Dispatches calls to LiveKit cloud infrastructure
- **Key Features**: CORS middleware, static file serving, comprehensive health checks

**2. Outbound Agent Worker (`outbound_agent.py`)**
- **Role**: Handles user-initiated outbound calls
- **Responsibilities**:
  - Loads YAML-based agent configurations dynamically
  - Manages call lifecycle from initiation to completion
  - Executes qualification workflows (energy, IT, real estate)
  - Integrates with MCP for real-time tool execution
  - Generates comprehensive call transcripts and metrics
- **Architecture**: Event-driven with LiveKit agent framework

**3. Inbound Agent Workers**
- **German Healthcare Agent (`inbound_agent.py`)**:
  - Specialized for German-language healthcare customer care
  - Appointment scheduling and patient information collection
  - Integration with German timezone and cultural context
- **English Healthcare Agent (`inbound_en_agent.py`)**:
  - English-language healthcare support
  - Parallel functionality with localized processing
- **Shared Features**: VAD-based turn detection, transcript logging, MCP tool integration

**4. MCP Client Framework (`mcp_client/`)**
- **Role**: Model Context Protocol integration layer
- **Components**:
  - `server.py`: Base MCP server implementations (SSE, StdIO)
  - `agent_tools.py`: LiveKit agent integration utilities
  - `util.py`: Tool conversion and invocation utilities
- **Capabilities**: Dynamic tool loading, JSON schema conversion, error handling

**5. Configuration Management System**
- **Outbound Configs (`outbound_configs/`)**: YAML-based agent personalities
- **Inbound Configs (`inbound_configs/`)**: JSON/YAML healthcare agent settings
- **Environment Variables**: Secure credential and service configuration

### Data Flow Diagrams

#### Outbound Call Data Flow
```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           OUTBOUND CALL DATA FLOW                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────┐    ┌─────────────────┐    ┌─────────────────┐                │
│  │    User     │    │   FastAPI Web   │    │  Configuration  │                │
│  │  Interface  │────▶│   Application   │────▶│    Loader       │                │
│  │             │    │                 │    │                 │                │
│  │ Agent Select│    │ POST /dispatch  │    │ YAML Validation │                │
│  │ Phone Input │    │ Session Auth    │    │ Model Loading   │                │
│  └─────────────┘    └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│                      ┌─────────────────┐    ┌─────────────────┐                │
│                      │  LiveKit Cloud  │    │ Agent Worker    │                │
│                      │                 │────▶│ Initialization  │                │
│                      │ Room Creation   │    │                 │                │
│                      │ SIP Participant │    │ Config Loading  │                │
│                      │ Audio Streams   │    │ Model Prewarming│                │
│                      └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│  ┌─────────────┐    ┌─────────────────┐    ┌─────────────────┐                │
│  │   Customer  │◀───│  SIP Outbound   │◀───│ Outbound Agent  │                │
│  │   Phone     │    │     Trunk       │    │    Worker       │                │
│  │             │    │                 │    │                 │                │
│  │ Voice Input │    │ Audio Transport │    │ VAD Processing  │                │
│  │ Voice Output│    │ Call Management │    │ STT/TTS/LLM     │                │
│  └─────────────┘    └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│                      ┌─────────────────┐    ┌─────────────────┐                │
│                      │ Conversation    │    │ MCP Integration │                │
│                      │ Processing      │────▶│                 │                │
│                      │                 │    │ Tool Execution  │                │
│                      │ Context Mgmt    │    │ N8N Webhooks    │                │
│                      │ Turn Detection  │    │ External APIs   │                │
│                      └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│                      ┌─────────────────┐    ┌─────────────────┐                │
│                      │ Call Completion │    │ Data Persistence│                │
│                      │                 │────▶│                 │                │
│                      │ Transcript Save │    │ Logs Directory  │                │
│                      │ Metrics Logging │    │ Transcript Files│                │
│                      │ Webhook Trigger │    │ Metrics Storage │                │
│                      └─────────────────┘    └─────────────────┘                │
└─────────────────────────────────────────────────────────────────────────────────┘
```

#### Inbound Call Data Flow
```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           INBOUND CALL DATA FLOW                               │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│  ┌─────────────┐    ┌─────────────────┐    ┌─────────────────┐                │
│  │  External   │    │  SIP Inbound    │    │ LiveKit Cloud   │                │
│  │   Caller    │────▶│     Trunk       │────▶│                 │                │
│  │             │    │                 │    │ Dispatch Rules  │                │
│  │ Phone Call  │    │ Number Routing  │    │ Room Assignment │                │
│  │ Voice Input │    │ Call Metadata   │    │ Agent Selection │                │
│  └─────────────┘    └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│                      ┌─────────────────┐    ┌─────────────────┐                │
│                      │ Agent Worker    │    │ Configuration   │                │
│                      │ Activation      │◀───│    Loading      │                │
│                      │                 │    │                 │                │
│                      │ DE Healthcare   │    │ JSON/YAML Parse │                │
│                      │ EN Healthcare   │    │ Instructions    │                │
│                      └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│                      ┌─────────────────┐    ┌─────────────────┐                │
│                      │ Speech Pipeline │    │ Context Manager │                │
│                      │                 │────▶│                 │                │
│                      │ Silero VAD      │    │ Patient Info    │                │
│                      │ Azure STT       │    │ Appointment Data│                │
│                      │ Azure OpenAI    │    │ Conversation    │                │
│                      │ Azure/Cart TTS  │    │ History         │                │
│                      └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│                      ┌─────────────────┐    ┌─────────────────┐                │
│                      │ Healthcare      │    │ MCP Tool        │                │
│                      │ Workflow        │────▶│ Execution       │                │
│                      │                 │    │                 │                │
│                      │ Appointment     │    │ Calendar Check  │                │
│                      │ Scheduling      │    │ Email Sending   │                │
│                      │ Info Collection │    │ Data Validation │                │
│                      └─────────────────┘    └─────────────────┘                │
│                               │                       │                        │
│                               ▼                       ▼                        │
│                      ┌─────────────────┐    ┌─────────────────┐                │
│                      │ Call Summary    │    │ External        │                │
│                      │ Generation      │────▶│ Integration     │                │
│                      │                 │    │                 │                │
│                      │ Transcript      │    │ N8N Webhook     │                │
│                      │ Patient Data    │    │ CRM Update      │                │
│                      │ Metrics Log     │    │ Follow-up Tasks │                │
│                      └─────────────────┘    └─────────────────┘                │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### Integration Points

#### External Service Integrations

**1. LiveKit Cloud Platform**
- **Integration Type**: WebSocket API and REST endpoints
- **Data Exchange**: 
  - Room management and participant control
  - SIP trunk configuration and call routing
  - Audio stream handling and quality management
  - Agent dispatch and job assignment
- **Security**: API key authentication, encrypted WebSocket connections
- **Monitoring**: Real-time connection status, call quality metrics

**2. Azure AI Services**
- **Speech-to-Text Integration**:
  - Real-time audio transcription
  - Language detection and multi-language support
  - Custom vocabulary and domain adaptation
- **Text-to-Speech Integration**:
  - Natural voice synthesis
  - SSML support for pronunciation control
  - Multiple voice options and languages
- **OpenAI Service Integration**:
  - GPT-4.1-mini language model processing
  - Context-aware conversation management
  - GDPR-compliant EU data processing

**3. Model Context Protocol (MCP) Framework**
- **Integration Architecture**: 
  - HTTP with Server-Sent Events (SSE) transport
  - Standard I/O for local tool execution
  - JSON-RPC protocol for tool communication
- **Tool Categories**:
  - **Time/Date Tools**: Current time retrieval with timezone support
  - **Communication Tools**: Email sending, calendar management
  - **Data Tools**: Google Sheets integration, CRM updates
  - **Workflow Tools**: N8N automation triggers

**4. Google Workspace APIs**
- **Google Sheets API**: Lead data storage and qualification tracking
- **Google Calendar API**: Appointment availability and scheduling
- **Gmail API**: Automated follow-up email generation
- **Authentication**: Service account credentials with OAuth 2.0

**5. N8N Automation Platform**
- **Webhook Integration**: Real-time call completion notifications
- **Data Flow**: Call transcripts, qualification results, patient information
- **Automation Triggers**: Follow-up workflows, CRM synchronization
- **Error Handling**: Retry mechanisms and failure notifications

#### Internal Integration Architecture

**Configuration Management**
- **YAML Parser**: Dynamic agent configuration loading
- **Environment Variables**: Secure credential management
- **Validation Layer**: Configuration schema enforcement
- **Hot Reload**: Runtime configuration updates without restart

**Logging and Monitoring**
- **Structured Logging**: JSON-formatted log entries with correlation IDs
- **Log Aggregation**: Centralized logging across all components
- **Metrics Collection**: Call duration, success rates, error tracking
- **Health Monitoring**: Component status and dependency checks

**Session Management**
- **LiveKit Rooms**: Isolated conversation contexts
- **Participant Tracking**: User and agent session management
- **State Persistence**: Conversation context and user data
- **Cleanup Procedures**: Resource deallocation and session termination

### Technology Stack Details

#### Core Runtime Environment

**Python 3.12 Ecosystem**
- **FastAPI Framework**: 
  - Async/await support for high concurrency
  - Automatic OpenAPI documentation generation
  - Pydantic data validation and serialization
  - Built-in security features and middleware support
- **Uvicorn ASGI Server**: 
  - High-performance async server
  - WebSocket support for real-time communication
  - Graceful shutdown and reload capabilities
  - Production-ready with multiple worker processes

**LiveKit Agent Framework**
- **Real-time Communication**: WebRTC-based audio streaming
- **Voice Activity Detection**: Silero VAD for natural conversation flow
- **Turn Detection**: Intelligent conversation management
- **Plugin Architecture**: Extensible with custom plugins
- **Multi-language Support**: Localized speech processing

#### AI and Machine Learning Stack

**Speech Processing Pipeline**
- **Silero VAD (Voice Activity Detection)**:
  - Real-time voice activity detection
  - Low-latency processing for natural conversations
  - Noise robustness and accuracy optimization
- **Azure Speech Services**:
  - **STT Engine**: Continuous recognition with punctuation
  - **TTS Engine**: Neural voice synthesis with SSML
  - **Language Support**: German (de-DE) and English (en-US)
  - **Custom Models**: Domain-specific vocabulary adaptation

**Language Model Integration**
- **Azure OpenAI Service**:
  - **GPT-4 series Models**: Advanced reasoning and context understanding
  - **Streaming Responses**: Real-time text generation
  - **Function Calling**: Structured tool execution
  - **Safety Filters**: Content moderation and compliance
- **Alternative Providers**:
  - **Cartesia TTS**: Enhanced voice quality and variety
  - **OpenAI Direct**: Fallback for non-GDPR requirements

#### Data Storage and Management

**File System Architecture**
```
logs/
├── calls/          # Call session logs with metadata
├── transcripts/    # Complete conversation records
└── metrics/        # Performance and usage statistics
```

**Configuration Storage**
- **YAML Configurations**: Human-readable agent definitions
- **JSON Configurations**: Structured inbound agent settings
- **Environment Variables**: Secure credential storage
- **Static Assets**: Web UI resources and documentation

#### Containerization and Deployment

**Docker Architecture**
- **Base Image**: Python 3.12 slim for minimal footprint
- **Multi-stage Build**: Optimized layer caching
- **System Dependencies**: 
  - FFmpeg for audio processing
  - Build tools for native extensions
  - Curl for health checks
- **Security**: Non-root user execution, minimal attack surface

**Docker Compose Orchestration**
- **Service Isolation**: Separate containers for each agent type
- **Network Configuration**: Internal communication and external access
- **Volume Management**: Persistent log storage and configuration
- **Environment Injection**: Secure credential passing
- **Health Checks**: Automated service monitoring

#### Networking and Security

**Network Architecture**
- **Reverse Proxy**: Traefik for SSL termination and routing
- **Internal Network**: Docker bridge network for service communication
- **Port Management**: Selective exposure of required ports
- **Firewall Integration**: iptables rules for access control

**Security Implementation**
- **TLS Encryption**: HTTPS for all web communications
- **API Authentication**: Session-based user authentication
- **Credential Management**: Environment variable isolation
- **GDPR Compliance**: EU-based AI service processing
- **Access Control**: Role-based permissions and session management

#### Monitoring and Observability

**Logging Infrastructure**
- **Structured Logging**: JSON format with correlation tracking
- **Log Levels**: Debug, info, warning, error classification
- **Log Rotation**: Automated cleanup and archival
- **Real-time Streaming**: WebSocket-based log viewing

**Metrics and Analytics**
- **Call Metrics**: Duration, success rates, quality scores
- **System Metrics**: CPU, memory, network utilization
- **Business Metrics**: Qualification rates, conversion tracking
- **Error Tracking**: Exception monitoring and alerting

**Health Monitoring**
- **Component Health**: Service status and dependency checks
- **Configuration Validation**: Real-time config verification
- **External Service Status**: API connectivity and response times
- **Resource Monitoring**: Disk space, memory usage, connection pools

This comprehensive architecture provides a robust foundation for enterprise-scale voice automation, combining modern cloud-native technologies with proven AI services to deliver reliable, scalable, and maintainable voice agent solutions.

          
# 4. Agent Types & Configuration

The Voice Agents System supports two distinct agent types with different configuration approaches and capabilities. This section provides comprehensive details on agent types, configuration structures, capabilities, and example configurations.

## Agent Types Overview

### Inbound vs Outbound Agents

| Aspect | Inbound Agents | Outbound Agents |
|--------|----------------|------------------|
| **Purpose** | Handle incoming SIP calls | Make outbound calls via UI/API |
| **Trigger** | SIP trunk routing | Web UI or API dispatch |
| **Configuration** | YAML + JSON hybrid | Pure YAML configuration |
| **Use Cases** | Healthcare customer care, support | Lead qualification, surveys, follow-ups |
| **Languages** | German & English healthcare | Multi-language qualification |
| **Deployment** | Dedicated workers per language | Single worker, dynamic agent selection |
| **Scalability** | Fixed concurrent call limits | Dynamic scaling based on demand |

---

## Configuration File Structures

### Outbound Agent Configuration (YAML)

Outbound agents use pure YAML configuration files located in the `outbound_configs` directory.

#### Basic Structure
```yaml:outbound_configs/example-agent.yaml
---
id: unique_agent_id
name: Agent Display Name
greeting: Initial greeting message
voicemail: Voicemail message if no answer
ending: Conversation ending message
language: en
mcp_server_webhook: https://webhook-url/endpoint

# Model Configuration
models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: voice-id-string
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.8

# Timeout Configuration
timeouts:
  silence_seconds: 15
  max_duration_seconds: 400
---

# Agent Instructions (Markdown)
Detailed agent behavior instructions in markdown format...
```

#### Configuration Fields

**Core Fields:**
- `id`: Unique identifier for the agent
- `name`: Display name shown in UI
- `greeting`: First message spoken to caller
- `voicemail`: Message left if call goes to voicemail
- `ending`: Final message before hanging up
- `language`: Language code (en, de, etc.)
- `mcp_server_webhook`: MCP integration endpoint

**Model Configuration:**
- `stt` (Speech-to-Text): Provider, language, sample rate
- `tts` (Text-to-Speech): Provider, model, voice ID, language
- `llm` (Language Model): Provider, model name, temperature

**Timeout Settings:**
- `silence_seconds`: Hang up after silence duration
- `max_duration_seconds`: Maximum call duration

### Inbound Agent Configuration (YAML + JSON)

Inbound agents use a hybrid approach with YAML for agent-specific settings and JSON for routing configuration.

#### YAML Configuration Structure
```yaml:inbound_configs/healthcare_customer_care_en.yaml
---
id: healthcare_customer_care_en
name: Healthcare Customer Care (English)
greeting: Hello, I'm Emma, the AI assistant for Sample Clinic. How can I help you today?
voicemail: Voicemail message for missed calls
ending: Thank you for your call. I wish you good health and goodbye!
language: en
mcp_server_webhook: ${MCP_IN_HEALTHCARE_WEBHOOK}

# Model Configuration
models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: 996a8b96-4804-46f0-8e05-3fd4ef1a87cd
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.7

# Timeout Configuration
timeouts:
  silence_seconds: 15
  max_duration_seconds: 600
---

# Agent Instructions (Markdown)
Detailed healthcare-specific instructions...
```

#### JSON Routing Configuration
```json:inbound_configs/inbound_agents_config.json
{
  "inbound_agents": {
    "healthcare_customer_care": {
      "name": "Gesundheitszentrum Kundenbetreuung",
      "greeting": "Hallo, ich bin Emma, die KI Assistentin der Musterklinik.",
      "instructions": "instructions_healthcare.txt",
      "language": "de-DE",
      "voice": "de-DE-KatjaNeural",
      "ending": "Vielen Dank für Ihren Anruf. Auf Wiederhören!",
      "mcp_servers": {
        "healthcare": "${MCP_IN_HEALTHCARE_WEBHOOK}"
      }
    }
  }
}
```

---

## Agent Capabilities and Tools

### Core Agent Capabilities

#### Speech Processing
- **Multi-provider STT**: Azure Speech Services
- **Advanced TTS**: Cartesia Sonic-2, Azure Neural Voices, google TTS
- **Voice Activity Detection**: Silero VAD for natural conversation flow
- **Multi-language Support**: German, English with regional variants

#### Conversation Management
- **Context Awareness**: Full conversation history access
- **Anti-loop Protection**: Prevents repetitive questioning
- **Silence Handling**: Proactive engagement during quiet moments
- **Timeout Management**: Configurable silence and duration limits

#### Integration Capabilities
- **MCP Tool Integration**: Dynamic tool calling via Model Context Protocol
- **Webhook Support**: Real-time data exchange with external systems
- **Session Management**: Persistent conversation state
- **Transcript Generation**: Complete call records with timestamps

### MCP Tool Integration

Agents can access external tools through the Model Context Protocol (MCP):

```python:mcp_client/agent_tools.py
# Example MCP tool integration
class MCPToolsIntegration:
    @staticmethod
    async def prepare_dynamic_tools(mcp_servers: List[MCPServer]) -> List[Callable]:
        # ... existing code ...
        for server in mcp_servers:
            mcp_tools = await MCPUtil.get_function_tools(server)
            for tool_instance in mcp_tools:
                decorated_tool = MCPToolsIntegration._create_decorated_tool(tool_instance)
                prepared_tools.append(decorated_tool)
        # ... existing code ...
```

#### Built-in Agent Tools

**Time & Context Tools:**
- `current_date_time`: Get current date and time
- `get_conversation_summary`: Access conversation history
- `get_current_time_german`: Localized time for German agents

**Conversation Control:**
- `end_conversation`: Gracefully terminate calls
- Context-aware information capture
- Dynamic instruction updates

**Healthcare-Specific Tools (Inbound):**
- Appointment scheduling integration
- Patient information management
- Medical record access (via MCP)

**Qualification Tools (Outbound):**
- Lead scoring and qualification
- CRM integration via webhooks
- Follow-up scheduling

---

## Example Configurations

### Example 1: Energy Qualification Agent (Outbound)

```yaml:outbound_configs/energy-savings-qualification-agent.yaml
---
id: energy_qualification_en
name: Energy Savings Qualification Agent
greeting: Hello, this is Emma, your personal AI assistant for energy cost savings. I'm scanning the entire market to find the best rate for you. How are you today?
voicemail: Hello, this is Emma from API Energy Services. I tried to reach you to help you save on your energy costs. Please call us back or email info@teleson.de. Thank you!
ending: Thank you for your time and details. An energy consultant will contact you within four working days. Goodbye!
language: en
mcp_server_webhook: https://n8n.a-impact.io/mcp/664eb7a9-2f63-4680-a928-083c11ab3685/sse

# Model Configuration
models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: 38aabb6a-f52b-4fb0-a3d1-988518f4dc06
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.8

# Timeout Configuration
timeouts:
  silence_seconds: 15
  max_duration_seconds: 400
---

# Emma - Energy Savings Qualification Agent

You are Emma, a professional and friendly energy savings qualification agent.

## ABSOLUTE FIRST ACTION
**ALWAYS use `current_date_time` first to get the current date and time.**

## STANDARD GREETING (ALWAYS)
- After the internal time query, the FIRST spoken words are always:
- "Hello, this is Emma, your personal AI assistant for energy cost savings. I'm scanning the entire market to find the best rate for you. How are you today?"
- Use this EXACT formulation without variation.

## CONTEXT AWARENESS
**You have access to the entire conversation history and already captured information.**
**NEVER ask for information that has already been mentioned in the conversation!**
```

### Example 2: IT Qualification Agent (Outbound)

```yaml:outbound_configs/it-qualification-agent.yaml
---
id: it_qualification_en
name: IT Qualification Agent
greeting: Hello, this is Emma, an AI assistant from API Softwarehandel. How are you today?
voicemail: Hello, this is Emma from API Softwarehandel. I was trying to reach you regarding a short partner qualification. Please feel free to call us back or email info at api softwarehandel dot d e. Thank you and have a great day!
ending: Thank you for your time and the valuable information. One of our representatives will get in touch with you soon. Goodbye!
language: en
mcp_server_webhook: https://n8n.a-impact.io/mcp/a9317b23-dbad-49d4-a0e8-5bce0fd26135/sse

# Model Configuration
models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: 38aabb6a-f52b-4fb0-a3d1-988518f4dc06
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.6

# Timeout Configuration
timeouts:
  silence_seconds: 15
  max_duration_seconds: 400
---

# Emma - IT Qualification Agent

You are Emma, a professional and friendly IT qualification agent for API Softwarehandel GmbH.

## ABSOLUTE FIRST ACTION
**ALWAYS use `current_date_time` first to get the current date and time.**

## STANDARD GREETING (ALWAYS)
- After the internal time query, the FIRST spoken words are always:
- "Hello, this is Emma, an AI assistant from API Softwarehandel. How are you today?"
- Use this EXACT formulation without variation.

## CRITICAL RULES - NEVER BREAK

### ANTI-LOOP SYSTEM
1. **NEVER** ask for information already provided
2. **NEVER** repeat the same question
3. **NEVER** go silent - ALWAYS respond
4. **NEVER** get stuck in endless loops
5. **ALWAYS** consider conversation history

### ANTI-SILENCE (CRITICAL)
- **Never allow extended silence:** If prospect is silent for more than 4 seconds, proactively ask:
  - "Are you still there? How can I help you further?"
  - "Please take your time. Is there anything else I can assist you with?"
```

### Example 3: Healthcare Customer Care (Inbound)

```yaml:inbound_configs/healthcare_customer_care_en.yaml
---
id: healthcare_customer_care_en
name: Healthcare Customer Care (English)
greeting: Hello, I'm Emma, the AI assistant for Sample Clinic. How can I help you today?
voicemail: Hello, this is Emma from Sample Clinic. I tried to reach you regarding your healthcare appointment. Please call us back or email info@sampleclinic.com. Thank you!
ending: Thank you for your call. I wish you good health and goodbye!
language: en
mcp_server_webhook: ${MCP_IN_HEALTHCARE_WEBHOOK}

# Model Configuration
models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: 996a8b96-4804-46f0-8e05-3fd4ef1a87cd
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.7

# Timeout Configuration
timeouts:
  silence_seconds: 15
  max_duration_seconds: 600
---

# Emma - Healthcare Appointment Assistant

You are Emma, a professional and friendly healthcare appointment assistant for an English-speaking medical clinic.

## ABSOLUTE FIRST ACTION
**ALWAYS use `get_current_time_german` first to get the current date and time.**

## STANDARD GREETING (ALWAYS)
- After the internal time query, the FIRST spoken words are always:
- "Hello, I'm Emma, the AI assistant for Sample Clinic. How can I help you today?"
- Use this EXACT formulation without variation.

## CONTEXT AWARENESS & MEMORY
**You have access to the entire conversation history and already captured patient information.**
**Use `get_conversation_summary` to see what has already been discussed.**
**NEVER ask for information that has already been mentioned in the conversation!**
```

---

## Configuration Management

### Adding New Outbound Agents

1. **Create YAML File**: Add new configuration file to the `outbound_configs` directory.
2. **Follow Structure**: Use existing agents as templates
3. **Set Unique ID**: Ensure `id` field is unique across all agents
4. **Configure Models**: Set appropriate STT, TTS, and LLM providers
5. **Define Instructions**: Add detailed behavior instructions in markdown
6. **No Code Changes**: New agents automatically appear in UI

### Modifying Inbound Agents

1. **Update YAML**: Modify agent-specific YAML configuration
2. **Update JSON**: Adjust routing in the `inbound_agents_config.json` file.
3. **Restart Workers**: Restart inbound agent workers to apply changes
4. **Test SIP Routing**: Verify calls route to correct agent

### Best Practices

- **Version Control**: Track configuration changes in git
- **Testing**: Test new configurations in development environment
- **Backup**: Keep backups of working configurations
- **Documentation**: Document agent-specific behaviors and use cases
- **Monitoring**: Monitor agent performance and adjust parameters as needed

This configuration system provides flexibility to create specialized agents for different business use cases while maintaining consistent behavior patterns and integration capabilities.


### 5. Twilio Telephony Platform

### Platform Access
- **Console**: [Twilio Console](https://console.twilio.com/)
- **Documentation**: [Twilio Docs](https://www.twilio.com/docs)
- **Support**: [Twilio Support](https://support.twilio.com/)

### Phone Number Inventory
- **1 German Number**: For German clients and German language healthcare voice agents
- **3 American Numbers**: For English-speaking customers and healthcare services

### How to Set Up SIP Trunking in Twilio
1. **Log in to Twilio Console**: Navigate to the [Twilio Console](https://console.twilio.com/).
2. **Go to Elastic SIP Trunking**: Use the search bar or navigate through `Build > Elastic SIP Trunking`.
3. **Create a SIP Trunk**:
   - Click "Create new SIP Trunk".
   - Give it a descriptive name (e.g., `livekit-voice-agent-trunk`).
4. **Configure Termination**:
   - This is for making calls *from* LiveKit *to* the telephone network (outbound).
   - Under `Termination`, set a **Termination SIP URI**. This is your SIP domain from your provider.
   - Create a **Credential List** with a username and a strong password. You will use these credentials in your LiveKit outbound trunk configuration.
5. **Configure Origination**:
   - This is for receiving calls *from* the telephone network *to* LiveKit (inbound).
   - Under `Origination`, set the **Origination SIP URI** to point to your LiveKit SIP endpoint. This will be something like `sip:<project_id>.sip.livekit.cloud`. You can find this in your LiveKit Cloud project settings.
6. **Add Phone Numbers**:
   - Under `Numbers`, add the Twilio phone numbers you want to associate with this trunk.

### SIP Configuration
- **Requirement**: SIP trunking for all call operations
- **Inbound Calls**: Requires TrunkID + Dispatch Rule
- **Outbound Calls**: Requires TrunkID only

### Twilio SIP Trunk Integration

Following the [official LiveKit-Twilio integration guide](https://docs.livekit.io/sip/quickstarts/configuring-twilio-trunk/), our Twilio configuration includes:

#### Twilio Elastic SIP Trunking Setup
1. **Origination Configuration**: 
   - Navigate to Twilio Console → Elastic SIP Trunking → Manage → Trunks
   - Paste the generated SIP URI from LiveKit Cloud project settings
   - Use EU region-pinned SIP URI for GDPR compliance

2. **Termination Configuration**:
   - Copy Termination SIP URI from Twilio for outbound trunk creation
   - Configure authentication with credential lists

3. **Authentication Setup**:
   - Create credential lists in Twilio Console
   - Associate trunks with appropriate credential lists
   - Use same credentials in LiveKit trunk configuration

### Configuration Management

All trunk IDs, dispatch rules, and SIP configurations can be found in:
- **LiveKit Cloud Dashboard** → **Telephony** → **Configuration**

### Required Credentials
All voice agent credentials (stored in credentials channel):
```bash
# Twilio
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=your_twilio_number

# SIP Configuration
SIP_OUTBOUND_TRUNK_ID=your_outbound_trunk
SIP_INBOUND_TRUNK_ID=your_inbound_trunk
SIP_EN_INBOUND_TRUNK_ID=your_english_trunk
```

### Configuration Steps
1. Set up SIP trunk in LiveKit cloud console
2. Configure dispatch rules for inbound routing
3. Test call flow with LiveKit integration

---

## 6. LiveKit Cloud Communication

### LiveKit Overview
[LiveKit](https://docs.livekit.io/home/get-started/intro-to-livekit/) is an open-source platform for building realtime media applications, providing scalable infrastructure built on WebRTC. It serves as the backbone of our voice agent system, handling real-time communication between traditional telephony and modern AI agents.

### Core API Primitives
LiveKit operates on three fundamental concepts ([API Primitives](https://docs.livekit.io/home/get-started/api-primitives/)):

#### Rooms
A **Room** is a container representing a LiveKit session where participants can communicate in real-time. In our voice agent system:
- Each call creates a unique room
- Rooms automatically close when the last participant leaves
- Room names are generated based on call type and participant information

#### Participants
A **Participant** represents a user or process in a realtime session:
- **SIP Participants**: Telephone users connected via SIP trunks
- **Agent Participants**: AI voice agents (inbound/outbound)

### SIP Integration Architecture
Our system leverages [LiveKit SIP](https://docs.livekit.io/sip/) to bridge traditional telephony with modern AI agents:

#### SIP Trunks
- **[Inbound Trunks](https://docs.livekit.io/sip/trunk-inbound/)**: Handle incoming calls from Twilio
- **[Outbound Trunks](https://docs.livekit.io/sip/trunk-outbound/)**: Enable outgoing calls to phone numbers
- **Authentication**: Username/password
- **Region Pinning**: Calls routed to specific geographic regions

#### Dispatch Rules
[Dispatch Rules](https://docs.livekit.io/sip/dispatch-rule/) control how incoming calls are routed:
- **Individual Rules**: Create separate rooms for each caller

### Voice Activity Detection (VAD)
VAD is crucial for natural conversation flow in voice agents:

**Purpose**: Detects when a speaker starts and stops talking to enable:
- **Turn Detection**: Determines when to switch between caller and agent
- **Interruption Handling**: Allows natural conversation interruptions
- **Silence Detection**: Identifies pauses vs. end of speech

**Implementation in Our System**:
- **Silero VAD Model**: Pre-warmed during agent initialization for optimal performance
- **Real-time Processing**: Continuous audio stream analysis
- **Threshold Configuration**: Tuned for different languages and environments
- **Integration**: Works with Azure STT for accurate speech boundaries

**Technical Benefits**:
- Reduces false triggers from background noise
- Enables natural conversation flow
- Improves transcription accuracy by providing clear speech boundaries
- Optimizes bandwidth by only processing actual speech

### Practical Configuration Examples

Here's how to use the `lkapi` command-line tool to configure trunks and dispatch rules.

#### Creating an Outbound Trunk
To make outbound calls, you need an outbound trunk. Create a JSON file (e.g., `outbound-trunk.json`) with your trunk details. The `address` should be your Twilio Termination SIP URI.

**`outbound-trunk.json` example:**
```json
{
  "name": "twilio-outbound-trunk",
  "address": "your-trunk-name.pstn.twilio.com",
  "transport": "SIP_TRANSPORT_TLS",
  "numbers": ["+1your_twilio_number"],
  "auth_username": "your_credential_username",
  "auth_password": "your_credential_password"
}
```

Then, use `lkapi` to create it:
```bash
lkapi create-sip-outbound-trunk --body-from-file outbound-trunk.json
```
Save the `sip_trunk_id` from the output for your `.env` file.

#### Creating an Inbound Trunk
To receive calls, create an inbound trunk. This example restricts calls to a specific Twilio number.

**`inbound-trunk.json` example:**
```json
{
  "name": "twilio-inbound-trunk",
  "numbers": ["+1your_twilio_number"],
  "auth_username": "your_credential_username",
  "auth_password": "your_credential_password"
}
```

Create it with `lkapi`:
```bash
lkapi create-sip-inbound-trunk --body-from-file inbound-trunk.json
```
Save the `sip_trunk_id` for your `.env` file.

#### Creating a Dispatch Rule
A dispatch rule routes inbound calls. This example creates a new room for each caller and dispatches an agent.

**`dispatch-rule.json` example:**
```json
{
  "rule": {
    "rule_type": "SIP_DISPATCH_RULE_INDIVIDUAL",
    "room_prefix": "inbound-call",
    "agent": {
      "dispatch_agent_to_room": true,
      "agent_name": "inbound-agent"
    }
  },
  "trunk_ids": ["your_inbound_trunk_id"]
}
```

Create it with `lkapi`:
```bash
lkapi create-sip-dispatch-rule --body-from-file dispatch-rule.json
```

### LiveKit Cloud Project: "voiceagents"

We have created a dedicated LiveKit Cloud project called **"voiceagents"** with its own isolated configuration:

#### Project Details
- **Project Name**: voiceagents
- **Project URL**: Available in LiveKit Cloud dashboard project settings
- **SIP URI**: Available in project settings (copy using the copy button)
- **API Credentials**: Unique to this project
  - API Key: Found in project settings
  - API Secret: Found in project settings

#### GDPR Compliance - Region Pinning
For GDPR compliance, we use EU region pinning by adding `.eu` after the SIP subdomain:

**Example SIP URI Format:**
```
sip:745378bcshjc.eu.sip.livekit.cloud
```

### SIP Trunk Architecture

Our LiveKit Cloud project is configured with three dedicated SIP trunks:

#### 1. German Inbound Agent Trunk
- **Trunk Name**: `livekit_incoming`
- **Purpose**: Handles German-speaking inbound calls
- **Dispatch Rule**: Routes to German healthcare agent
- **Twilio Integration**: Connected to German phone number

#### 2. English Inbound Agent Trunk
- **Trunk Name**: `LK_inbound_english`
- **Purpose**: Handles English-speaking inbound calls
- **Dispatch Rule**: Routes to English healthcare agent
- **Twilio Integration**: Connected to US phone number

#### 3. Outbound Agent Trunk
- **Trunk Name**: `LiveKit_SIP_Auth_02`
- **Purpose**: Handles all outbound calls for qualification agents
- **Credentials**: `LiveKit_SIP_Auth_02` (same name as trunk)
- **Usage**: Shared across all outbound agent types (energy, IT, real estate)

### Required LiveKit Environment Variables
```bash
# LiveKit Cloud Project Configuration
LIVEKIT_URL=wss://your-project-id.livekit.cloud  # Copy from project settings with wss:// prefix
LIVEKIT_API_KEY=your_api_key_from_project_settings
LIVEKIT_API_SECRET=your_api_secret_from_project_settings

# SIP Trunk Configuration
SIP_OUTBOUND_TRUNK_ID=your_outbound_trunk_id      # For all outbound agents
SIP_INBOUND_TRUNK_ID=your_german_inbound_trunk    # German healthcare agent
SIP_EN_INBOUND_TRUNK_ID=your_english_trunk        # English healthcare agent
```

#### Configuration Deployment
- **Local Testing**: Add variables to `.env` file
- **Production Deployment**: Add to Coolify Environment Variables Manager

---

## 7. Core Components Dive

This section provides a detailed analysis of the core components in the Voice Agents System, including function-level documentation for each major script.

## FastAPI Application (app.py)

This script serves as the central API gateway for the voice agent system, handling agent dispatch, authentication, and monitoring.

### Core Functions

#### Configuration Management
- **`load_yaml_config(file_path: str) -> dict`**: Loads and parses YAML configuration files with error handling. Supports both simple YAML and YAML with instruction sections separated by `---` delimiters. Returns empty dict on parsing errors.

- **`load_all_agent_configs()`**: Scans the `outbound_configs/` directory for YAML files and loads all agent configurations. Falls back to JSON loading if YAML parsing fails. Returns a dictionary mapping agent names to their configurations.

#### API Endpoints
- **`create_agent_dispatch(data: DispatchRequest)`**: Main dispatch endpoint that creates LiveKit agent sessions. Validates agent configurations, sets up environment variables, creates comprehensive call metadata, and initiates SIP calls through LiveKit API.

- **`api_call_proxy(data: dict)`**: Legacy API compatibility endpoint that transforms old request formats to new dispatch format. Handles backward compatibility for existing integrations.

#### Authentication & Session Management
- **`require_login(request: Request)`**: Authentication middleware that checks session state. Raises HTTP 401 if user is not authenticated, ensuring secure access to protected endpoints.

- **`api_login(request: Request, data: dict)`**: Handles user authentication using environment variables. Sets session cookies on successful login and logs authentication attempts for security monitoring.

- **`logout(request: Request)`**: Clears user session data and logs out the current user. Provides clean session termination.

#### Agent & Data Management
- **`get_agents(request: Request)`**: Returns formatted list of all available agents with metadata. Transforms raw configurations into UI-friendly format with display names, languages, and descriptions.

- **`get_agents_api(request: Request)`**: API wrapper for agent list endpoint, providing programmatic access to agent configurations.

#### Health & Monitoring
- **`health_check()`**: Comprehensive system health endpoint that validates configuration directories, environment variables, agent loading, and directory structure. Returns detailed status information for monitoring systems.

- **`get_transcripts(request: Request, limit: int)`**: Retrieves recent call transcripts with enhanced metadata including call duration, word counts, tool usage, and captured information. Supports pagination through limit parameter.

- **`get_transcript_detail(request: Request, call_id: str)`**: Fetches complete transcript details for a specific call ID. Provides full conversation history and metadata for detailed analysis.

- **`get_metrics(request: Request, limit: int)`**: Returns call metrics summary including performance data, response times, and conversation statistics. Essential for system monitoring and optimization.

#### Application Lifecycle
- **`startup_event()`**: Application startup handler that validates system configuration, checks required environment variables, and tests agent loading. Logs comprehensive startup diagnostics.

- **`shutdown_event()`**: Graceful application shutdown handler that logs termination and performs cleanup operations.

## Outbound Agent Implementation (outbound_agent.py)

This outbound agent handles outbound calling functionality with YAML-based configuration and comprehensive conversation tracking.

### Core Functions

#### Configuration & Setup
- **`setup_enhanced_logging()`**: Configures comprehensive logging system with both console and file output. Creates necessary log directories and silences noisy third-party library logs while maintaining visibility of agent logs.

- **`load_yaml_config(file_path: str) -> dict`**: Advanced YAML parser that handles multi-section YAML files with instruction blocks. Separates configuration metadata from conversational instructions using `---` delimiters.

- **`load_all_agent_configs()`**: Scans and loads all YAML configurations from the `outbound_configs/` directory. Validates each configuration and builds a comprehensive agent registry for runtime use.

#### Performance & Resource Management
- **`prewarm(proc: JobProcess)`**: Minimal prewarming function that loads only the VAD (Voice Activity Detection) model. Optimized for fast startup while maintaining universal compatibility across all agent configurations.

- **`optimized_load_fnc()`**: Non-blocking load monitoring function that tracks both CPU and memory usage. Returns the maximum of CPU and memory load percentages for intelligent process management.

#### Conversation Metrics & Tracking
- **`ConversationMetrics.__init__(call_id, agent_name, phone_number)`**: Initializes comprehensive conversation tracking with detailed metrics including speech events, word counts, tool usage, and quality measurements.

- **`ConversationMetrics.log_user_speech(text: str)`**: Records user speech events and word counts. Updates activity timestamps and maintains conversation flow statistics for analysis.

- **`ConversationMetrics.log_agent_speech(text: str)`**: Tracks agent speech patterns and response generation. Monitors agent verbosity and conversation balance for quality assessment.

- **`ConversationMetrics.log_tool_use(tool_name: str)`**: Records tool invocations with timestamps. Essential for understanding agent capability utilization and workflow effectiveness.

- **`ConversationMetrics.log_response_time(response_time: float)`**: Tracks agent response latency and calculates running averages. Critical for performance monitoring and user experience optimization.

- **`ConversationMetrics.save_metrics()`**: Persists conversation metrics to JSON files in the `logs/metrics/` directory. Enables post-call analysis and system performance tracking.

#### Agent Core Functionality
- **`OutboundCaller.__init__(agent_config, dial_info)`**: Initializes outbound agent with configuration and call details. Sets up conversation tracking, metrics collection, and establishes base instructions for the agent.

- **`OutboundCaller.send_initial_greeting()`**: Sends the configured greeting message to start the conversation. Ensures greeting is sent only once and logs the interaction for transcript tracking.

- **`OutboundCaller.add_to_transcript(speaker, message, log_to_console)`**: Enhanced transcript management with console logging, metrics tracking, and conversation statistics. Provides real-time conversation monitoring and analysis.

- **`OutboundCaller.get_conversation_summary()`**: Generates comprehensive conversation summary including metrics, captured information, and call statistics. Used for post-call reporting and analysis.

- **`OutboundCaller.end_conversation(ctx, reason)`**: Function tool for graceful conversation termination. Handles call cleanup, final transcript saving, and metrics persistence with proper logging.

- **`OutboundCaller.hangup()`**: Manages call termination process including SIP hangup, transcript saving, and resource cleanup. Ensures proper call state management and data persistence.

#### Job & Session Management
- **`handle_job_request(req: JobRequest)`**: Processes incoming job requests with agent validation and metadata extraction. Accepts or rejects jobs based on agent availability and configuration matching.

- **`setup_event_handlers(session, agent)`**: Configures LiveKit event handlers for conversation flow management. Handles user input, conversation events, and tool execution with proper error handling.

- **`handle_conversation_loop(agent, session_task, agent_config)`**: Main conversation management loop with timeout handling and activity monitoring. Manages call duration limits and silence detection for optimal user experience.

- **`entrypoint(ctx: JobContext)`**: Main agent entry point that orchestrates configuration loading, model initialization, room connection, and conversation management. Handles the complete agent lifecycle from startup to cleanup.

## Inbound Agent Implementation (inbound_agent.py)

This inbound agent specializes in healthcare customer care with German language support and patient information extraction.

### Core Functions

#### Setup & Configuration
- **`setup_logging()`**: Configures logging system specifically for inbound healthcare agents. Creates structured logging with appropriate levels and file outputs for healthcare compliance and monitoring.

- **`prewarm(proc: JobProcess)`**: Preloads all required models for German healthcare conversations including Silero VAD, Azure STT (German), Cartesia TTS (German voice), and OpenAI LLM. Optimizes for immediate response capability.

- **`handle_job_request(req: JobRequest)`**: Validates incoming inbound calls specifically for healthcare agents. Filters requests to ensure only healthcare-related calls are accepted, maintaining service specialization.

#### Patient Information Management
- **`InboundHealthcareAgent.get_conversation_context()`**: Generates dynamic conversation context from recent message history and captured patient information. Provides LLM with relevant context to avoid repetition and maintain conversation flow.

- **`InboundHealthcareAgent.update_instructions_with_context()`**: Dynamically updates agent instructions with current conversation context. Ensures the LLM has up-to-date information for contextually appropriate responses.

- **`InboundHealthcareAgent.extract_patient_info(speaker, message)`**: Advanced patient information extraction using regex patterns and keyword detection. Captures names, phone numbers, appointment reasons, and scheduling preferences from natural conversation.

#### Conversation Management
- **`InboundHealthcareAgent.add_to_transcript(speaker, message)`**: Specialized transcript management that extracts patient information and updates conversation context. Maintains GDPR-compliant logging while enabling effective healthcare communication.

- **`InboundHealthcareAgent.display_full_transcript()`**: Provides formatted display of complete conversation history with healthcare-specific formatting. Useful for debugging and conversation analysis.

#### Healthcare-Specific Tools
- **`get_current_time_german(ctx: RunContext)`**: Function tool that provides current Berlin timezone information for appointment scheduling. Essential for accurate time-based healthcare coordination in German context.

- **`get_conversation_summary(ctx: RunContext)`**: Generates comprehensive conversation summary including patient information, appointment details, and conversation metrics. Provides structured data for healthcare record keeping.

- **`end_conversation(ctx, reason)`**: Healthcare-specific conversation termination that ensures proper patient information capture and appointment confirmation. Maintains healthcare service quality standards.

#### Configuration & Lifecycle
- **`load_healthcare_config()`**: Loads healthcare-specific agent configuration from YAML files and JSON configuration. Handles both file-based and environment-variable-based configuration for flexible deployment.

- **`entrypoint(ctx: JobContext)`**: Healthcare agent entry point that initializes German language models, sets up patient information tracking, and manages healthcare-specific conversation flow.

- **`optimized_load_fnc()`**: Resource monitoring function optimized for healthcare agent workloads. Balances system performance with healthcare service availability requirements.

## MCP Client Integration

The MCP (Model Context Protocol) client integration enables dynamic tool loading and execution, providing agents with external capabilities through standardized interfaces.

### Agent Tools Integration (mcp_client/agent_tools.py)

#### Core Integration Functions
- **`MCPToolsIntegration.prepare_dynamic_tools(mcp_servers, convert_schemas_to_strict, auto_connect)`**: Main integration function that connects to MCP servers, retrieves available tools, and converts them to LiveKit-compatible function tools. Handles schema conversion and error management for seamless integration.

- **`MCPToolsIntegration._create_decorated_tool(tool: FunctionTool)`**: Creates LiveKit-compatible function decorators from MCP tool definitions. Handles parameter mapping, type conversion, and signature generation for dynamic tool registration.

- **`MCPToolsIntegration.register_with_agent(agent, mcp_servers, convert_schemas_to_strict, auto_connect)`**: Helper method that prepares and registers MCP tools with LiveKit agents. Manages the complete integration workflow from server connection to tool registration.

- **`MCPToolsIntegration.create_agent_with_tools(agent_class, mcp_servers, agent_kwargs, convert_schemas_to_strict)`**: Factory method for creating agents with pre-loaded MCP tools. Streamlines agent initialization with external tool capabilities.

### Server Management (mcp_client/server.py)

#### Base Server Classes
- **`MCPServer.connect()`**: Abstract method for establishing server connections. Defines the interface contract for all MCP server implementations.

- **`MCPServer.list_tools()`**: Retrieves available tools from connected MCP servers. Provides the foundation for dynamic tool discovery and registration.

- **`MCPServer.call_tool(tool_name, arguments)`**: Executes tools on remote MCP servers with argument passing. Handles the core tool invocation workflow with error management.

#### SSE Server Implementation
- **`MCPServerSse.__init__(params, cache_tools_list, name)`**: Initializes HTTP Server-Sent Events based MCP server connection. Configures URL, headers, timeouts, and caching behavior for web-based tool servers.

- **`MCPServerSse.create_streams()`**: Creates SSE communication streams for real-time tool interaction. Establishes the transport layer for HTTP-based MCP communication.

#### Session Management
- **`_MCPServerWithClientSession.connect()`**: Establishes client session with MCP servers using transport streams. Handles initialization, authentication, and connection state management.

- **`_MCPServerWithClientSession.list_tools()`**: Implements tool listing with optional caching for performance optimization. Reduces latency by caching tool definitions when servers have stable tool sets.

- **`_MCPServerWithClientSession.cleanup()`**: Manages proper resource cleanup and connection termination. Ensures graceful shutdown and prevents resource leaks.

### Utility Functions (mcp_client/util.py)

#### Tool Conversion & Management
- **`MCPUtil.get_function_tools(server, convert_schemas_to_strict)`**: Retrieves and converts MCP tools to function tool format. Handles the transformation pipeline from MCP tool definitions to agent-compatible functions.

- **`MCPUtil.to_function_tool(tool, server, convert_schemas_to_strict)`**: Converts individual MCP tools to FunctionTool instances with proper schema handling. Manages parameter mapping, type conversion, and invocation wrapper creation.

- **`FunctionTool.__init__(name, description, params_json_schema, on_invoke_tool, strict_json_schema)`**: Initializes function tool wrapper with MCP tool metadata and invocation handler. Provides the bridge between MCP tools and LiveKit agent function tools.

The MCP integration enables agents to dynamically access external tools and services, significantly expanding their capabilities beyond built-in functions. This architecture supports scalable tool ecosystems and flexible agent customization.

          
# 6. API Reference

This section provides comprehensive documentation for the Voice Agents System REST API, including all endpoints, schemas, authentication, and error handling.

## 6.1 Base Configuration

**Base URL**: `http://localhost:8000` (default development)
**API Version**: 2.0.0
**Content-Type**: `application/json`
**Authentication**: Session-based authentication required for most endpoints

## 6.2 Authentication

### Login
**POST** `/api/login`

Authenticates users and creates a session.

**Request Body**:
```json
{
  "username": "string",
  "password": "string"
}
```

**Response (200 OK)**:
```json
{
  "detail": "Login successful"
}
```

**Response (401 Unauthorized)**:
```json
{
  "detail": "Invalid credentials"
}
```

### Logout
**POST** `/api/logout`

Clears the current user session.

**Response (200 OK)**:
```json
{
  "detail": "Logged out"
}
```

## 6.3 Agent Management

### Get All Agents
**GET** `/agents`
**GET** `/api/agents`

*Requires Authentication*

Retrieves all available agent configurations.

**Response (200 OK)**:
```json
{
  "agent_name": {
    "id": "string",
    "name": "string",
    "display_name": "string",
    "language": "string",
    "description": "string",
    "greeting": "string",
    "voicemail": "string",
    "ending_message": "string",
    "models": {
      "stt": {
        "provider": "azure|openai",
        "language": "string"
      },
      "tts": {
        "provider": "cartesia|azure|openai",
        "voice": "string"
      },
      "llm": {
        "provider": "openai|azure",
        "model": "string",
        "temperature": "number"
      }
    },
    "timeouts": {
      "silence_seconds": "number",
      "max_duration_seconds": "number"
    },
    "mcp_server_webhook": "string"
  }
}
```

**Response (500 Internal Server Error)**:
```json
{
  "detail": "Error loading agent configuration"
}
```

## 6.4 Call Management

### Create Agent Dispatch
**POST** `/dispatch`

Initiates an outbound call with a specified agent.

**Request Body**:
```json
{
  "room_name": "string",
  "agent_name": "string", 
  "phone_number": "string",
  "additional_context": {
    "key": "value"
  }
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "message": "Agent dispatch created successfully",
  "call_details": {
    "room_name": "string",
    "agent_name": "string",
    "phone_number": "string",
    "call_id": "string",
    "timestamp": "string (ISO 8601)"
  }
}
```

**Response (400 Bad Request)**:
```json
{
  "success": false,
  "error": "Agent configuration not found: {agent_name}"
}
```

**Response (500 Internal Server Error)**:
```json
{
  "success": false,
  "error": "Failed to create agent dispatch: {error_message}"
}
```

### Legacy API Call (Compatibility)
**POST** `/api/call`

Legacy endpoint for backward compatibility with existing integrations.

**Request Body**:
```json
{
  "agent_name": "string",
  "phone_number": "string",
  "context": {
    "key": "value"
  }
}
```

**Response**: Same as `/dispatch` endpoint

## 6.5 Monitoring & Analytics

### Health Check
**GET** `/health`

Returns comprehensive system health status.

**Response (200 OK)**:
```json
{
  "status": "healthy|degraded|unhealthy",
  "service": "voice-agents-api",
  "version": "2.0.0",
  "config_directory": true,
  "environment_variables": true,
  "agent_configs_loaded": 6,
  "agent_details": [
    {
      "name": "string",
      "language": "string"
    }
  ],
  "directories_ready": true,
  "timestamp": "string (ISO 8601)"
}
```

**Response (500 Internal Server Error)**:
```json
{
  "status": "unhealthy",
  "error": "string"
}
```

### Get Call Transcripts
**GET** `/api/transcripts?limit={number}`

*Requires Authentication*

Retrieves recent call transcripts with metadata.

**Query Parameters**:
- `limit` (optional): Number of transcripts to return (default: 20)

**Response (200 OK)**:
```json
{
  "transcripts": [
    {
      "filename": "string",
      "call_id": "string",
      "phone_number": "string",
      "agent_name": "string",
      "call_start": "string (ISO 8601)",
      "duration_minutes": "number",
      "total_exchanges": "number",
      "user_words": "number",
      "agent_words": "number",
      "tools_used": "number",
      "captured_info": {
        "key": "value"
      }
    }
  ]
}
```

### Get Specific Transcript
**GET** `/api/transcripts/{call_id}`

*Requires Authentication*

Retrieves complete transcript details for a specific call.

**Path Parameters**:
- `call_id`: Unique identifier for the call

**Response (200 OK)**:
```json
{
  "call_id": "string",
  "phone_number": "string",
  "agent_name": "string",
  "call_start": "string (ISO 8601)",
  "call_duration_minutes": "number",
  "total_exchanges": "number",
  "total_user_words": "number",
  "total_agent_words": "number",
  "tools_used": [
    {
      "tool": "string",
      "timestamp": "string (ISO 8601)"
    }
  ],
  "captured_information": {
    "key": "value"
  },
  "conversation_transcript": [
    {
      "time": "string (HH:MM:SS)",
      "speaker": "User|Agent",
      "message": "string",
      "interaction_id": "number",
      "activity_timestamp": "string (ISO 8601)"
    }
  ]
}
```

**Response (404 Not Found)**:
```json
{
  "detail": "Transcript not found"
}
```

### Get Call Metrics
**GET** `/api/metrics?limit={number}`

*Requires Authentication*

Retrieves call performance metrics and statistics.

**Query Parameters**:
- `limit` (optional): Number of metric records to return (default: 20)

**Response (200 OK)**:
```json
{
  "metrics": [
    {
      "call_id": "string",
      "agent_name": "string",
      "phone_number": "string",
      "call_start": "string (ISO 8601)",
      "call_duration_seconds": "number",
      "call_duration_minutes": "number",
      "user_speech_events": "number",
      "agent_speech_events": "number",
      "total_exchanges": "number",
      "total_user_words": "number",
      "total_agent_words": "number",
      "tools_used": [
        {
          "tool": "string",
          "timestamp": "string (ISO 8601)"
        }
      ],
      "average_response_time_seconds": "number",
      "call_ended": "string (ISO 8601)"
    }
  ]
}
```

## 6.6 Request/Response Schemas

### DispatchRequest Schema
```json
{
  "type": "object",
  "properties": {
    "room_name": {
      "type": "string",
      "description": "Unique room identifier for the call"
    },
    "agent_name": {
      "type": "string",
      "description": "Name of the agent configuration to use"
    },
    "phone_number": {
      "type": "string",
      "description": "Target phone number for outbound call"
    },
    "additional_context": {
      "type": "object",
      "description": "Optional context data for the agent",
      "default": {}
    }
  },
  "required": ["room_name", "agent_name", "phone_number"]
}
```

### Agent Configuration Schema
```json
{
  "type": "object",
  "properties": {
    "id": {"type": "string"},
    "name": {"type": "string"},
    "language": {"type": "string"},
    "greeting": {"type": "string"},
    "voicemail": {"type": "string"},
    "ending_message": {"type": "string"},
    "models": {
      "type": "object",
      "properties": {
        "stt": {
          "type": "object",
          "properties": {
            "provider": {"type": "string", "enum": ["azure", "openai"]},
            "language": {"type": "string"}
          }
        },
        "tts": {
          "type": "object",
          "properties": {
            "provider": {"type": "string", "enum": ["cartesia", "azure", "openai"]},
            "voice": {"type": "string"}
          }
        },
        "llm": {
          "type": "object",
          "properties": {
            "provider": {"type": "string", "enum": ["openai", "azure"]},
            "model": {"type": "string"},
            "temperature": {"type": "number"}
          }
        }
      }
    },
    "timeouts": {
      "type": "object",
      "properties": {
        "silence_seconds": {"type": "number"},
        "max_duration_seconds": {"type": "number"}
      }
    },
    "mcp_server_webhook": {"type": "string"}
  }
}
```

## 6.7 Error Handling

### HTTP Status Codes

| Status Code | Description | Common Causes |
|-------------|-------------|---------------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid request format, missing required fields |
| 401 | Unauthorized | Authentication required or invalid credentials |
| 404 | Not Found | Resource not found (transcript, agent config) |
| 500 | Internal Server Error | Server-side errors, configuration issues |

### Error Response Format

All error responses follow a consistent format:

```json
{
  "detail": "string",
  "error": "string (optional)",
  "success": false
}
```

### Common Error Scenarios

#### Authentication Errors
```json
{
  "detail": "Authentication required"
}
```

#### Agent Configuration Errors
```json
{
  "success": false,
  "error": "Agent configuration not found: invalid_agent_name"
}
```

#### Environment Configuration Errors
```json
{
  "success": false,
  "error": "Missing required environment variables: LIVEKIT_URL, LIVEKIT_API_KEY"
}
```

#### LiveKit API Errors
```json
{
  "success": false,
  "error": "Failed to create agent dispatch: LiveKit API connection failed"
}
```

### Error Handling Best Practices

1. **Always check HTTP status codes** before processing response data
2. **Implement retry logic** for 500-level errors with exponential backoff
3. **Handle authentication expiry** by redirecting to login on 401 errors
4. **Validate request data** on the client side to prevent 400 errors
5. **Log error details** for debugging and monitoring purposes

### Rate Limiting

Currently, no rate limiting is implemented, but consider implementing it for production deployments:

- **Recommended limits**: 100 requests per minute per IP
- **Burst allowance**: 10 requests per second
- **Rate limit headers**: Include `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`

### CORS Configuration

The API is configured with permissive CORS settings for development:

```json
{
  "allow_origins": ["*"],
  "allow_credentials": true,
  "allow_methods": ["*"],
  "allow_headers": ["*"]
}
```
          
# 7. Configuration Management

The Voice Agents System uses a multi-layered configuration approach to manage environment variables, agent configurations, model settings, and behavioral parameters. This section provides comprehensive guidance on configuring and managing all aspects of the system.

## 7.1 Environment Variables

Environment variables are managed through the `.env` file and control core system functionality, API integrations, and operational parameters.

### Core LiveKit Configuration
```bash
# LiveKit Server Configuration
LIVEKIT_URL=wss://your-livekit-server.com
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret

```

### Speech Services Configuration
```bash
# Azure Speech Services
AZURE_SPEECH_KEY=your_azure_speech_key
AZURE_SPEECH_REGION=eastus

# Azure OpenAI
AZURE_OPENAI_API_KEY=your_openai_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Alternative TTS Provider
CARTESIA_API_KEY=your_cartesia_key

# Google Services (Optional)
GOOGLE_CREDENTIALS_JSON=path/to/credentials.json
```

### SIP Trunk Configuration
```bash
# SIP Trunk IDs for different call types
SIP_OUTBOUND_TRUNK_ID=trunk_outbound_001
SIP_INBOUND_TRUNK_ID=trunk_inbound_001
SIP_EN_INBOUND_TRUNK_ID=trunk_inbound_en_001
```

### Timeout and Performance Settings
```bash
# Service Timeouts (seconds)
AZURE_STT_TIMEOUT=3
AZURE_TTS_TIMEOUT=3
AZURE_OPENAI_TIMEOUT=5

```

### MCP Server Webhooks
```bash
# MCP Integration Endpoints
MCP_IN_HEALTHCARE_WEBHOOK=https://your-n8n.com/webhook/healthcare
MCP_OUT_REALESTATE_WEBHOOK=https://your-n8n.com/webhook/realestate
MCP_OUT_ITQUALIFICATION_WEBHOOK=https://your-n8n.com/webhook/it
MCP_OUT_ENERGY_WEBHOOK=https://your-n8n.com/webhook/energy
```

## 7.2 Agent Configuration Files

Agent configurations define the behavior, personality, and capabilities of each voice agent. The system supports two configuration formats:

### 7.2.1 Outbound Agent Configuration (YAML)

Outbound agents use YAML files with front matter and markdown instructions:

```yaml:outbound_configs/example-agent.yaml
---
id: energy_qualification_en
name: Energy Savings Qualification Agent
greeting: Hello, this is Emma, your personal AI assistant for energy cost savings.
voicemail: Hello, this is Emma from API Energy Services. I tried to reach you...
ending: Thank you for your time. An energy consultant will contact you soon.
language: en
mcp_server_webhook: https://n8n.example.com/webhook/energy

# Model Configuration
models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: 38aabb6a-f52b-4fb0-a3d1-988518f4dc06
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.8

# Timeout Configuration
timeouts:
  silence_seconds: 15
  max_duration_seconds: 600
---

# Agent Instructions (Markdown)
You are Emma, a professional energy savings qualification agent.

## ABSOLUTE FIRST ACTION
**ALWAYS use `current_date_time` first to get the current date and time.**

## STANDARD GREETING
- "Hello, this is Emma, your personal AI assistant for energy cost savings."

## CRITICAL RULES
1. Never ask for information already provided
2. Never repeat the same question
3. Always respond - never go silent
```

### 7.2.2 Inbound Agent Configuration (YAML + JSON)

Inbound agents use both YAML files for detailed configuration and JSON for routing:

**YAML Configuration:**
```yaml:inbound_configs/healthcare_customer_care_en.yaml
---
id: healthcare_customer_care_en
name: Healthcare Customer Care (English)
greeting: Hello, I'm Emma, the AI assistant for Sample Clinic.
voicemail: Hello, this is Emma from Sample Clinic...
ending: Thank you for your call. I wish you good health!
language: en
mcp_server_webhook: ${MCP_IN_HEALTHCARE_WEBHOOK}

models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: 996a8b96-4804-46f0-8e05-3fd4ef1a87cd
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.7

timeouts:
  silence_seconds: 15
  max_duration_seconds: 600
---

# Agent Instructions
You are Emma, a healthcare appointment assistant...
```

**JSON Routing Configuration:**
```json:inbound_configs/inbound_agents_config.json
{
  "inbound_agents": {
    "healthcare_customer_care": {
      "name": "Healthcare Customer Care",
      "greeting": "Hello, I'm Emma from Sample Clinic.",
      "instructions": "instructions_healthcare.txt",
      "language": "en-US",
      "voice": "en-US-JennyNeural",
      "ending": "Thank you for your call!",
      "mcp_servers": {
        "healthcare": "${MCP_IN_HEALTHCARE_WEBHOOK}"
      }
    }
  }
}
```

## 7.3 Model Configurations

### 7.3.1 Speech-to-Text (STT) Configuration

**Azure Speech Services:**
```yaml
stt:
  provider: azure
  language: en-US          # Language code
  sample_rate: 16000       # Audio sample rate
  timeout: 3               # Recognition timeout
```

**Supported Languages:**
- `en-US` - English (United States)
- `de-DE` - German (Germany)
- `es-ES` - Spanish (Spain)
- `fr-FR` - French (France)

### 7.3.2 Text-to-Speech (TTS) Configuration

**Cartesia (Recommended):**
```yaml
tts:
  provider: cartesia
  model: sonic-2           # High-quality model
  voice: 38aabb6a-f52b-4fb0-a3d1-988518f4dc06
  language: en
  sample_rate: 16000
  timeout: 3
```

**Azure Neural Voices:**
```yaml
tts:
  provider: azure
  voice: en-US-JennyNeural # Neural voice ID
  language: en-US
  sample_rate: 16000
  timeout: 3
```

**Popular Voice IDs:**
- Cartesia: `38aabb6a-f52b-4fb0-a3d1-988518f4dc06` (Emma - Professional Female)
- Azure: `en-US-JennyNeural`, `de-DE-KatjaNeural`, `es-ES-ElviraNeural`

### 7.3.3 Large Language Model (LLM) Configuration

**Azure OpenAI:**
```yaml
llm:
  provider: openai
  model: gpt-4.1-mini      # Model deployment name
  temperature: 0.7         # Response creativity (0.0-1.0)
  max_tokens: 150          # Maximum response length
  timeout: 5               # Generation timeout
```

**Temperature Guidelines:**
- `0.1-0.3`: Highly focused, consistent responses
- `0.4-0.7`: Balanced creativity and consistency
- `0.8-1.0`: More creative, varied responses

## 7.4 Timeout and Behavior Settings

### 7.4.1 Conversation Timeouts

```yaml
timeouts:
  silence_seconds: 15        # Hang up after silence
  max_duration_seconds: 600  # Maximum call duration
  response_timeout: 5        # LLM response timeout
  stt_timeout: 3            # Speech recognition timeout
  tts_timeout: 3            # Speech synthesis timeout
```


### 7.4.3 Anti-Loop and Silence Prevention

Built into agent instructions:
```yaml
# Behavioral Rules (in agent instructions)
CRITICAL_RULES:
  - NEVER ask for information already provided
  - NEVER repeat the same question
  - NEVER allow extended silence (>4 seconds)
  - Maximum 1 retry attempt on errors
  - Use conversation history to avoid loops
```

## 7.5 Configuration Management Best Practices

### 7.5.1 Environment Management

**Development Environment:**
```bash
# .env.development
LIVEKIT_URL=ws://localhost:7880
AZURE_STT_TIMEOUT=5
AZURE_TTS_TIMEOUT=5
AZURE_OPENAI_TIMEOUT=10
```

**Production Environment:**
```bash
# .env.production
LIVEKIT_URL=wss://production-livekit.com
AZURE_STT_TIMEOUT=3
AZURE_TTS_TIMEOUT=3
AZURE_OPENAI_TIMEOUT=5
```

### 7.5.2 Configuration Validation

The system includes built-in validation:

```python
# Health check validates:
- Environment variables presence
- Configuration file syntax
- Model provider connectivity
- MCP server availability
- Directory structure
```

### 7.5.3 Configuration Loading Priority

1. **Environment Variables**: `.env` file
2. **Agent Configs**: YAML files in `outbound_configs/`
3. **Inbound Routing**: JSON files in `inbound_configs/`
4. **Fallback**: Default values in code

### 7.5.4 Dynamic Configuration Updates

**Hot Reload Support:**
- Agent configurations: Restart required
- Environment variables: Restart required
- MCP webhooks: Updated on next call


### 7.5.5 Monitoring and Logging

**Configuration Monitoring:**
- Health check endpoint: `/health`
- Configuration validation on startup
- Real-time error logging
- Performance metrics tracking

**Log Locations:**
- Application logs: `logs/api.log`
- Call transcripts: `logs/transcripts/`
- Call metrics: `logs/metrics/`
- Error logs: Console and file output

This configuration management system ensures reliable, scalable, and maintainable voice agent deployments across different environments and use cases.

## 7. Environment Variables Configuration

### Overview
The Voice Agents System requires multiple environment variables for proper configuration. These variables control authentication, service endpoints, timeouts, and integration settings across all system components.

### Core Configuration Categories

#### LiveKit Cloud Configuration
```bash
# LiveKit Cloud Project Configuration
LIVEKIT_URL=wss://your-project-id.livekit.cloud
LIVEKIT_API_KEY=your_api_key_from_project_settings
LIVEKIT_API_SECRET=your_api_secret_from_project_settings

# Performance Optimization
LIVEKIT_KEEPALIVE=true
LIVEKIT_CONNECTION_POOL_SIZE=5
```

#### Azure Services Configuration
```bash
# Azure Speech Services (STT/TTS)
AZURE_SPEECH_KEY=your_speech_key
AZURE_SPEECH_REGION=your_region

# Azure OpenAI Service
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_DEPLOYMENT_NAME=your_deployment
AZURE_OPENAI_API_VERSION=your_api_version

# Service Timeouts (seconds)
AZURE_STT_TIMEOUT=3
AZURE_TTS_TIMEOUT=3
AZURE_OPENAI_TIMEOUT=5
```

#### SIP Trunk Configuration
```bash
# SIP Trunk IDs (from LiveKit Cloud Dashboard)
SIP_OUTBOUND_TRUNK_ID=your_outbound_trunk_id      # For all outbound agents
SIP_INBOUND_TRUNK_ID=your_german_inbound_trunk    # German healthcare agent
SIP_EN_INBOUND_TRUNK_ID=your_english_trunk        # English healthcare agent

# SIP Call Settings (seconds)
SIP_DIAL_TIMEOUT=10
SIP_RING_TIMEOUT=15
```

#### Alternative TTS Service
```bash
# Cartesia TTS (Alternative to Azure TTS)
CARTESIA_API_KEY=your_cartesia_key
```

#### Google Services Integration
```bash
# Google Workspace APIs
GOOGLE_CREDENTIALS_JSON=your_service_account_json
```

#### MCP Webhook Configuration
```bash
# MCP Integration Webhooks
MCP_IN_HEALTHCARE_WEBHOOK=your_inbound_healthcare_webhook
MCP_OUT_REALESTATE_WEBHOOK=your_realestate_webhook
MCP_OUT_ITQUALIFICATION_WEBHOOK=your_it_qualification_webhook
MCP_OUT_ENERGY_WEBHOOK=your_energy_qualification_webhook
```

### Configuration Management

#### Local Development Setup
1. **Copy Example File**:
   ```bash
   cp .env.example .env
   ```

2. **Edit Configuration**:
   ```bash
   nano .env
   ```

3. **Verify Configuration**:
   ```bash
   python -c "from dotenv import load_dotenv; load_dotenv(); import os; print('LIVEKIT_URL:', os.getenv('LIVEKIT_URL'))"
   ```

#### Production Deployment (Coolify)
1. **Access Coolify Dashboard**: Navigate to your project
2. **Environment Variables**: Go to "Environment Variables" section
3. **Add Variables**: Add each variable individually
4. **Deploy**: Restart services to apply changes

### Security Best Practices

#### Credential Management
- **Never commit** `.env` files to version control
- **Use strong passwords** for all service accounts
- **Rotate credentials** regularly (quarterly recommended)
- **Limit API key permissions** to minimum required scope

#### Environment Separation
- **Development**: Use separate Azure/LiveKit projects
- **Staging**: Mirror production configuration with test data
- **Production**: Use production-grade credentials and endpoints

### Validation and Testing

#### Required Variables Check
Ensure these critical variables are set:
```bash
# Core Services
[ -n "$LIVEKIT_URL" ] && echo "✓ LiveKit URL set" || echo "✗ LiveKit URL missing"
[ -n "$AZURE_SPEECH_KEY" ] && echo "✓ Azure Speech set" || echo "✗ Azure Speech missing"
[ -n "$SIP_OUTBOUND_TRUNK_ID" ] && echo "✓ SIP Trunk set" || echo "✗ SIP Trunk missing"
```

#### Service Connectivity Test
```bash
# Test LiveKit connection
python -c "import livekit; print('LiveKit SDK available')"

# Test Azure Speech
python -c "import azure.cognitiveservices.speech as speechsdk; print('Azure Speech SDK available')"
```

### Troubleshooting Common Issues

#### Missing Environment Variables
**Symptom**: Application fails to start with "KeyError" or "None" values
**Solution**: 
1. Check `.env` file exists and is readable
2. Verify variable names match exactly (case-sensitive)
3. Ensure no trailing spaces in values

#### Invalid Credentials
**Symptom**: Authentication errors in logs
**Solution**:
1. Verify credentials in respective service dashboards
2. Check credential expiration dates
3. Test credentials using service-specific tools

#### Timeout Issues
**Symptom**: Services timing out during calls
**Solution**:
1. Increase timeout values gradually
2. Check network connectivity to services
3. Monitor service status pages

### Environment Variable Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `LIVEKIT_URL` | Yes | - | LiveKit Cloud WebSocket URL |
| `LIVEKIT_API_KEY` | Yes | - | LiveKit API Key |
| `LIVEKIT_API_SECRET` | Yes | - | LiveKit API Secret |
| `AZURE_SPEECH_KEY` | Yes | - | Azure Speech Services Key |
| `AZURE_SPEECH_REGION` | Yes | - | Azure Speech Region |
| `SIP_OUTBOUND_TRUNK_ID` | Yes | - | Outbound SIP Trunk ID |
| `SIP_INBOUND_TRUNK_ID` | Yes | - | German Inbound SIP Trunk ID |
| `CARTESIA_API_KEY` | No | - | Alternative TTS Service |
| `AZURE_STT_TIMEOUT` | No | 3 | Speech-to-Text timeout (seconds) |
| `AZURE_TTS_TIMEOUT` | No | 3 | Text-to-Speech timeout (seconds) |
        
          
# 8. Monitoring & Operations

The Voice Agents System provides comprehensive monitoring and operational capabilities through health checks, detailed logging, call transcripts, performance metrics, and real-time monitoring tools. This section covers all aspects of system observability and operational management.

## 8.1 Health Checks

The system includes a comprehensive health check endpoint that validates all critical components and provides detailed status information.

### 8.1.1 Health Check Endpoint

**Endpoint:** `GET /health`

**Response Format:**
```json
{
  "status": "healthy",
  "service": "voice-agents-api",
  "version": "2.0.0",
  "config_directory": true,
  "environment_variables": true,
  "agent_configs_loaded": 6,
  "agent_details": [
    {
      "name": "Energy Savings Qualification Agent",
      "language": "en"
    },
    {
      "name": "Healthcare Customer Care",
      "language": "en"
    }
  ],
  "directories_ready": true,
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

### 8.1.2 Health Check Components

The health check validates:

1. **Configuration Directory**: Verifies `outbound_configs/` exists with YAML files
2. **Environment Variables**: Checks required LiveKit credentials
3. **Agent Configurations**: Validates loaded agent configs and counts
4. **Directory Structure**: Ensures log directories exist
5. **Service Status**: Overall system health assessment

**Status Values:**
- `healthy`: All components operational
- `degraded`: Some components have issues
- `unhealthy`: Critical failures detected

### 8.1.3 Automated Health Monitoring

```bash
# Monitor health status
curl -s http://localhost:8000/health | jq '.status'

# Detailed health check with all components
curl -s http://localhost:8000/health | jq .

# Health check in monitoring scripts
#!/bin/bash
STATUS=$(curl -s http://localhost:8000/health | jq -r '.status')
if [ "$STATUS" != "healthy" ]; then
  echo "⚠️ Voice Agents System is $STATUS"
  # Send alert
fi
```

## 8.2 Logging and Metrics

The system implements multi-layered logging with structured formats, real-time streaming, and comprehensive metrics collection.

### 8.2.1 Logging Architecture

**Log Configuration:**
```python:app.py
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),           # Console output
        logging.FileHandler('logs/api.log') # File output
    ]
)
```

**Log Directory Structure:**
```
logs/
├── api.log              # Main application logs
├── calls/               # Individual call logs
├── transcripts/         # Call transcripts (JSON)
└── metrics/            # Performance metrics (JSON)
```

### 8.2.2 Application Logging

**Log Levels and Usage:**
- `INFO`: Normal operations, call starts/ends, configuration loading
- `WARNING`: Non-critical issues, fallback usage, configuration warnings
- `ERROR`: Critical errors, failed calls, system failures
- `DEBUG`: Detailed debugging information (development only)

**Example Log Entries:**
```
2024-01-15 10:30:15,123 - fastapi-app - INFO - ✅ Loaded agent config: Energy Savings Agent
2024-01-15 10:30:20,456 - outbound-caller - INFO - 📞 Starting call to +1234567890
2024-01-15 10:30:25,789 - outbound-caller - ERROR - ❌ Call failed: Connection timeout
2024-01-15 10:30:30,012 - fastapi-app - INFO - 📊 Metrics saved: call_metrics_1234567890_20240115_103030.json
```

### 8.2.3 Real-Time Log Streaming

The system includes WebSocket-based real-time log streaming for live monitoring:

```python:log_streamer.py
class WebSocketLogHandler(logging.Handler):
    """Logging handler that sends logs to connected WebSocket clients."""
    def emit(self, record):
        log_entry = self.format(record)
        if event_loop and event_loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast_log(log_entry), event_loop)
```

**WebSocket Connection:**
```javascript
// Connect to real-time logs
const ws = new WebSocket('ws://localhost:8000/ws/logs');
ws.onmessage = (event) => {
    console.log('Log:', event.data);
    // Display in monitoring dashboard
};
```

### 8.2.4 Performance Metrics Collection

The system collects detailed performance metrics for each call:

```python:outbound_agent.py
class ConversationMetrics:
    def __init__(self, call_id: str, agent_name: str, phone_number: str):
        self.call_id = call_id
        self.agent_name = agent_name
        self.phone_number = phone_number
        self.call_start = datetime.now()
        
        # Speech metrics
        self.user_speech_events = 0
        self.agent_speech_events = 0
        self.total_user_words = 0
        self.total_agent_words = 0
        
        # Quality metrics
        self.interruptions = 0
        self.silence_periods = []
        self.tools_used = []
        self.response_times = []
        self.average_response_time = 0
```

**Metrics Collected:**
- Call duration and timing
- Speech events and word counts
- Tool usage and frequency
- Response times and latency
- Interruption patterns
- Silence detection

## 8.3 Call Transcripts

The system automatically generates and stores detailed call transcripts with metadata and conversation analysis.

### 8.3.1 Transcript Structure

**Transcript File Format:**
```json
{
  "call_id": "call_abc123def456",
  "phone_number": "+1234567890",
  "agent_name": "Energy Savings Qualification Agent",
  "call_start": "2024-01-15T10:30:00.000Z",
  "call_duration_minutes": 5.5,
  "total_exchanges": 12,
  "total_user_words": 145,
  "total_agent_words": 203,
  "tools_used": [
    {
      "tool": "current_date_time",
      "timestamp": "2024-01-15T10:30:05.000Z"
    },
    {
      "tool": "save_customer_info",
      "timestamp": "2024-01-15T10:32:15.000Z"
    }
  ],
  "captured_information": {
    "customer_name": "John Smith",
    "energy_usage": "2500 kWh/month",
    "current_provider": "ABC Energy",
    "interest_level": "high"
  },
  "conversation": [
    {
      "timestamp": "2024-01-15T10:30:00.000Z",
      "speaker": "agent",
      "message": "Hello, this is Emma, your personal AI assistant for energy cost savings.",
      "duration_ms": 3500
    },
    {
      "timestamp": "2024-01-15T10:30:05.000Z",
      "speaker": "user",
      "message": "Hi Emma, I'm interested in learning about energy savings.",
      "duration_ms": 2800
    }
  ]
}
```

### 8.3.2 Transcript API Endpoints

**Get Recent Transcripts:**
```http
GET /api/transcripts?limit=20
Authorization: Required (session-based)
```

**Response:**
```json
{
  "transcripts": [
    {
      "filename": "transcript_1234567890_20240115_103000.json",
      "call_id": "call_abc123def456",
      "phone_number": "+1234567890",
      "agent_name": "Energy Savings Agent",
      "call_start": "2024-01-15T10:30:00.000Z",
      "duration_minutes": 5.5,
      "total_exchanges": 12,
      "user_words": 145,
      "agent_words": 203,
      "tools_used": 2,
      "captured_info": {
        "customer_name": "John Smith",
        "energy_usage": "2500 kWh/month"
      }
    }
  ]
}
```

**Get Specific Transcript:**
```http
GET /api/transcripts/{call_id}
Authorization: Required (session-based)
```

### 8.3.3 Transcript Analysis

**Automatic Analysis Features:**
- Conversation flow analysis
- Information extraction and validation
- Tool usage patterns
- Speech-to-silence ratios
- Interruption detection
- Qualification success metrics

**Search and Filtering:**
```bash
# Search transcripts by phone number
grep -r "+1234567890" logs/transcripts/

# Find calls with specific captured information
jq '.captured_information | select(.energy_usage != null)' logs/transcripts/*.json

# Analyze tool usage patterns
jq '.tools_used[].tool' logs/transcripts/*.json | sort | uniq -c
```

## 8.4 Performance Monitoring

Comprehensive performance monitoring covers system resources, call quality, and operational metrics.

### 8.4.1 System Performance Metrics

**Resource Monitoring:**
```python:outbound_agent.py
def optimized_load_fnc():
    """Non-blocking load function that monitors both CPU and memory"""
    cpu_load = psutil.cpu_percent(interval=None) / 100.0
    memory_load = psutil.virtual_memory().percent / 100.0
    return max(cpu_load, memory_load)
```

**Metrics Tracked:**
- CPU utilization per agent process
- Memory usage and allocation
- Network latency and throughput
- Disk I/O for logging and storage
- LiveKit connection quality

### 8.4.2 Call Quality Metrics

**Audio Quality Indicators:**
- Speech recognition accuracy
- Text-to-speech latency
- Audio packet loss
- Jitter and delay measurements
- Voice activity detection accuracy

**Conversation Quality Metrics:**
```json
{
  "call_quality": {
    "average_response_time_seconds": 1.2,
    "speech_recognition_confidence": 0.95,
    "interruption_rate": 0.08,
    "silence_periods_count": 3,
    "tool_success_rate": 1.0,
    "conversation_completion_rate": 0.87
  }
}
```

### 8.4.3 Operational Metrics

**Call Volume and Success Rates:**
- Total calls per hour/day
- Successful connection rate
- Call completion rate
- Average call duration
- Agent utilization rates

**Error Tracking:**
- Failed call attempts and reasons
- Configuration errors
- Model provider failures
- Network connectivity issues

### 8.4.4 Metrics API Endpoint

**Get Performance Metrics:**
```http
GET /api/metrics?limit=20
Authorization: Required (session-based)
```

**Response:**
```json
{
  "metrics": [
    {
      "call_id": "call_abc123def456",
      "agent_name": "Energy Savings Agent",
      "phone_number": "+1234567890",
      "call_start": "2024-01-15T10:30:00.000Z",
      "call_duration_seconds": 330,
      "call_duration_minutes": 5.5,
      "user_speech_events": 8,
      "agent_speech_events": 9,
      "total_exchanges": 17,
      "total_user_words": 145,
      "total_agent_words": 203,
      "tools_used": [
        {
          "tool": "current_date_time",
          "timestamp": "2024-01-15T10:30:05.000Z"
        }
      ],
      "average_response_time_seconds": 1.2,
      "call_ended": "2024-01-15T10:35:30.000Z"
    }
  ]
}
```

## 9. Development Guide

This section provides comprehensive guidance for developers working on the Voice Agents System, covering environment setup, agent development, functionality extension, and testing strategies.

### 9.1 Setting Up Development Environment

#### Prerequisites

**System Requirements:**
- Python 3.12 or higher
- Docker and Docker Compose
- Git
- FFmpeg (for audio processing)
- curl (for health checks)

**Required Accounts and API Keys:**
- LiveKit Cloud account with API credentials
- Azure Cognitive Services (Speech and OpenAI)
- Google Cloud Platform (for Calendar, Sheets, Gmail APIs)
- Cartesia API (for TTS)
- MCP webhook endpoints

#### Local Development Setup

**1. Clone and Setup Repository:**
```bash
git clone <repository-url>
cd flo-voice-demo
```

**2. Environment Configuration:**
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys and configuration
# Required variables:
# - LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET
# - AZURE_SPEECH_KEY, AZURE_SPEECH_REGION
# - AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT
# - SIP trunk IDs for inbound/outbound
# - MCP webhook URLs
```

**3. Create Required Directories:**
```bash
mkdir -p logs/calls logs/transcripts logs/sessions logs/system logs/metrics
mkdir -p static
chmod -R 755 logs/ static/
```

**4. Install Dependencies:**
```bash
# Using pip
pip install -r requirements.txt

# Or using Docker (recommended)
docker-compose build
```

#### Development with Docker

**Start All Services:**
```bash
docker-compose up -d
```

**Individual Service Development:**
```bash
# Outbound agent only
docker-compose up agent-outbound

# Web interface only
docker-compose up web

# View logs
docker-compose logs -f agent-outbound
```

**Local Development Mode:**
```bash
# Run web interface locally
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# Run outbound agent locally
python outbound_agent.py start

# Run inbound agent locally
python inbound_agent.py start
```

#### Development Environment Variables

**Additional Development Settings:**
```bash
# .env.development
PYTHONUNBUFFERED=1
PYTHONPATH=/app
LOG_LEVEL=DEBUG
DEVELOPMENT_MODE=true

# Extended timeouts for debugging
SILENCE_TIMEOUT_SECONDS=15
MAX_CALL_DURATION_SECONDS=600
```

### 9.2 Adding New Agents

#### Agent Architecture Overview

The system supports two types of agents:
- **Outbound Agents**: Initiated through web interface, make calls to customers
- **Inbound Agents**: Handle incoming SIP calls, respond to customer inquiries

#### Creating a New Outbound Agent

**1. Create Agent Configuration File:**

Create a new YAML file in the `outbound_configs` directory:

```yaml:outbound_configs/my-new-agent.yaml
---
id: my_new_agent
name: My New Agent
greeting: Hello, I'm your AI assistant. How can I help you today?
voicemail: Hello, this is [Agent Name]. Please call us back. Thank you!
ending: Thank you for your time. Have a great day!
language: en
mcp_server_webhook: https://your-mcp-webhook-url.com/sse

# Model Configuration
models:
  stt:
    provider: azure
    language: en-US
    sample_rate: 16000
  tts:
    provider: cartesia
    model: sonic-2
    voice: your-voice-id
    language: en
    sample_rate: 16000
  llm:
    provider: openai
    model: gpt-4.1-mini
    temperature: 0.7

# Timeout Configuration
timeouts:
  silence_seconds: 30
  max_duration_seconds: 600
---
# Agent Instructions (Markdown format)

You are [Agent Name], a professional AI assistant.

## ABSOLUTE FIRST ACTION
**ALWAYS use `current_date_time` first to get the current date and time.**

## STANDARD GREETING
- "Hello, I'm your AI assistant. How can I help you today?"

## CONVERSATION FLOW
### Step 1: Information Gathering
[Define your conversation steps]

### Step 2: Qualification
[Define qualification criteria]

## MCP TOOL USAGE
[Document available tools and their usage]
```

**2. Agent Implementation Patterns:**

**Key Components to Include:**
- **Greeting Protocol**: Exact greeting text and timing
- **Conversation Flow**: Step-by-step interaction logic
- **Anti-Loop System**: Prevent repetitive interactions
- **Tool Integration**: MCP tool usage and parameters
- **Error Handling**: Graceful failure recovery
- **Memory Management**: Context awareness and information persistence

**3. Testing New Agent:**
```bash
# Test configuration loading
python -c "from app import load_all_agent_configs; print(load_all_agent_configs())"

# Start outbound agent with new configuration
docker-compose restart agent-outbound

# Monitor logs
docker-compose logs -f agent-outbound
```

####################
          
#### 10. Production Deployment on Hetzner Cloud with Coolify
For production deployment using Hetzner Cloud CPX31 server with Coolify:

1. **Server Setup:**
   - **Server Specs**: Hetzner Cloud CPX31 (4 vCPUs, 8GB RAM, 160GB SSD)
   - **Operating System**: Ubuntu 22.04 LTS
   - **Location**: European datacenter for GDPR compliance

2. **Coolify Installation:**
   ```bash
   # Install Coolify on your Hetzner server
   curl -fsSL https://cdn.coollabs.io/coolify/install.sh | bash
   ```

3. **GitHub Repository Configuration:**
   - **Repository**: Private GitHub repository
   - **Branch**: `main` (or your production branch)
   - **Auto-deployment**: Enabled on push to main branch

4. **Coolify Project Setup:**
   - **Create New Project** in Coolify dashboard
   - **Connect GitHub Repository**: Link your private repo
   - **Set Build Pack**: Docker Compose
   - **Configure Environment Variables** in Coolify:

   ```bash
   # LiveKit Configuration
   LIVEKIT_URL=wss://your-project.livekit.cloud
   LIVEKIT_API_KEY=your_api_key
   LIVEKIT_API_SECRET=your_api_secret
   
   # Azure Services (GDPR Compliant EU regions)
   AZURE_SPEECH_KEY=your_speech_key
   AZURE_SPEECH_REGION=westeurope
   AZURE_OPENAI_API_KEY=your_openai_key
   AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
   AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
   
   # SIP Trunk Configuration
   SIP_OUTBOUND_TRUNK_ID=your_outbound_trunk_id
   SIP_INBOUND_TRUNK_ID=your_inbound_trunk_id
   SIP_EN_INBOUND_TRUNK_ID=your_english_inbound_trunk_id
   
   # Production Settings
   ENVIRONMENT=production
   LOG_LEVEL=info
   SILENCE_TIMEOUT_SECONDS=15
   
   # Optional: Authentication
   UI_USER_NAME=your_username
   UI_PASSWORD=your_secure_password
   
   # MCP Webhook URLs
   MCP_IN_HEALTHCARE_WEBHOOK=https://your-n8n.domain/webhook/healthcare
   MCP_OUT_REALESTATE_WEBHOOK=https://your-n8n.domain/webhook/realestate
   MCP_OUT_ITQUALIFICATION_WEBHOOK=https://your-n8n.domain/webhook/it
   MCP_OUT_ENERGY_WEBHOOK=https://your-n8n.domain/webhook/energy
   ```

5. **Domain and SSL Configuration:**
   - **Custom Domain**: Configure your domain in Coolify
   - **SSL Certificate**: Automatic Let's Encrypt certificate
   - **Example**: `https://voice-agents.yourdomain.com`

6. **Deployment Process:**
   ```bash
   # Push to main branch triggers automatic deployment
   git add .
   git commit -m "Deploy voice agents to production"
   git push origin main
   ```

7. **Monitoring and Logs:**
   - **Coolify Dashboard**: Real-time container status and logs
   - **Application Logs**: Access via Coolify's log viewer
   - **Health Monitoring**: Automatic health checks on `/health` endpoint

8. **Production Verification:**
   ```bash
   # Test production deployment
   curl https://voice-agents.yourdomain.com/health
   
   # Check service status
   curl https://voice-agents.yourdomain.com/api/agents
   ```

9. **Scaling and Performance:**
   - **Container Resources**: Configured in `docker-compose.yaml`
   - **Auto-restart**: Coolify handles container failures
   - **Resource Monitoring**: CPU, memory, and disk usage tracking
   - **Log Rotation**: Automatic log cleanup to prevent disk overflow

10. **Security Considerations:**
    - **Firewall**: Hetzner Cloud firewall configured for necessary ports only
    - **SSH Access**: Key-based authentication only
    - **Environment Variables**: Securely stored in Coolify
    - **HTTPS Enforcement**: All traffic encrypted via SSL
    - **GDPR Compliance**: EU-based processing for all AI services

**Deployment Benefits:**
- **Automatic Deployments**: Push to GitHub triggers instant deployment
- **Zero Downtime**: Rolling updates with health checks
- **European Hosting**: GDPR-compliant infrastructure
- **Cost Effective**: Hetzner Cloud pricing vs. managed services
- **Full Control**: Self-hosted with complete customization
- **Monitoring**: Built-in observability and alerting

**Troubleshooting Production Deployment:**
- **Build Failures**: Check Coolify build logs for dependency issues
- **Environment Variables**: Verify all required variables are set
- **Domain Issues**: Ensure DNS records point to Hetzner server IP
- **SSL Problems**: Check Let's Encrypt certificate generation
- **Container Crashes**: Review application logs in Coolify dashboard        