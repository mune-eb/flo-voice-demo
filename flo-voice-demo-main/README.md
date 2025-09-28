# Voice Agent Demo – LiveKit Multi-Agent Voice System

A production-ready, modular voice agent system supporting both inbound and outbound calls, featuring dynamic agent configurations, MCP (Model Context Protocol) integration, and robust cloud telephony via LiveKit.

---

## Architecture Overview
```mermaid
graph TD
    subgraph User Interaction
        A[Web UI on FastAPI] -->|Initiates Call| B(POST /dispatch)
    end

    subgraph Call Processing
        B --> C{LiveKit API}
        C -->|Dispatches Job| D[Agent Worker Pool]
        D -->|Assigns Job| E{Appropriate Agent}
    end

    subgraph Agent Types
        E --> F[Outbound Agent]
        E --> G[Inbound Agent]
    end

    subgraph Outbound Agent Workflow
        F -->|Makes Outbound Call| H(SIP Trunk)
        H --> I[Customer]
        F -->|Executes Tools| J(MCP Server)
    end

    subgraph Inbound Agent Workflow
        K[External Caller] -->|Calls In| L(SIP Trunk)
        L -->|Routes to| G
        G -->|Executes Tools| J
    end

    subgraph Core Services
        M[FastAPI Server]
        N[LiveKit Cloud]
        O[Agent Workers]
        P[MCP Server]
    end

    subgraph Data and Logging
        E --> Q[Call Logs]
        E --> R[Transcripts]
        E --> S[Metrics]
    end

    A -- Serves UI & Endpoints --> M
    C -- Manages Rooms & SIP --> N
    D -- Run as Containers --> O
    J -- Handles External Integrations --> P
```

- **UI/API**: FastAPI serves a modern web UI (`index.html`) and REST endpoints
- **Outbound Agent Worker**: Handles UI-triggered calls with dynamic YAML configurations
- **Inbound Agent Workers**: Handles incoming SIP calls for healthcare (German & English)
- **MCP Integration**: Model Context Protocol for advanced tool execution and external integrations
- **LiveKit**: Manages rooms, SIP, and audio streaming

---

## Key Features

- **Dual Agent System**: Separate workers for inbound healthcare calls and outbound qualification calls
- **Dynamic Agent Types**: Add new agent personalities via YAML configs—no code changes needed
- **MCP Integration**: Advanced tool execution capabilities with external system integration
- **Multi-Language Support**: German and English healthcare agents
- **Modern UI**: Responsive web interface for call initiation and agent selection
- **Secure**: No public endpoints for agent workers; environment-based configuration
- **Scalable**: LiveKit handles SIP, room management, and load balancing
- **Comprehensive Logging**: Call transcripts, metrics, and real-time monitoring
- **Webhook Integration**: Call summaries sent to external automation systems

---

## Project Structure
```
flo-voice-demo/
├── app.py                    # FastAPI web server and API endpoints
├── index.html               # Modern web UI for call management
├── outbound_agent.py        # Outbound agent worker (YAML-configured)
├── inbound_agent.py         # Inbound healthcare agent (German)
├── inbound_en_agent.py      # Inbound healthcare agent (English)
├── log_streamer.py          # WebSocket log streaming service
├── requirements.txt         # Python dependencies
├── Dockerfile              # Container build configuration
├── docker-compose.yaml     # Multi-service deployment
├── outbound_configs/       # Outbound agent YAML configurations
│   ├── energie-qualifizierungsagentin.yaml
│   ├── energy-savings-qualification-agent.yaml
│   ├── it-qualification-agent.yaml
│   ├── it-qualifizierungsagentin.yaml
│   ├── lead-qualifizierungsagentin-immobilien.yaml
│   └── real-estate-lead-qualification-agent.yaml
├── inbound_configs/        # Inbound agent configurations
│   ├── healthcare_customer_care_en.yaml
│   ├── inbound_agents_config.json
│   └── instructions_healthcare.txt
├── mcp_client/             # MCP integration components
│   ├── init .py
│   ├── agent_tools.py      # MCP tool integration
│   ├── server.py           # MCP server implementation
│   └── util.py             # MCP utilities
├── static/                 # Static web assets
│   ├── logo-transparent.png
│   └── terms_of_use_voice_agent_demo.pdf
└── logs/                   # Runtime logs (auto-created)
├──── calls/              # Call session logs
├──── transcripts/        # Conversation transcripts
└──── metrics/            # Performance metrics

```

---

## Agent Types

### Outbound Agents (YAML-Configured)
- **Energy Qualification Agents**: German and English versions for energy savings qualification
- **IT Qualification Agents**: German and English versions for IT service qualification
- **Real Estate Lead Qualification**: German and English versions for property lead qualification

### Inbound Agents (Healthcare)
- **German Healthcare Agent**: Handles German-language healthcare customer care calls
- **English Healthcare Agent**: Handles English-language healthcare customer care calls

---

## Workflow: How Calls Work

### Outbound Calls (UI-Triggered)
1. **User Initiates**: User selects agent type and enters phone number in web UI
2. **FastAPI Validates**: Loads YAML config, validates request, dispatches to LiveKit
3. **Agent Worker**: Receives dispatch, dials number, executes conversation with MCP tools
4. **Completion**: Saves transcript, sends webhook, cleans up resources

### Inbound Calls (SIP-Triggered)
1. **SIP Call Received**: LiveKit routes incoming call to appropriate healthcare agent
2. **Agent Selection**: German or English agent based on configuration
3. **Conversation Handling**: Healthcare-specific tools and appointment management
4. **Completion**: Transcript saved, metrics logged, webhook sent

---

## API Endpoints

- `GET /` – Web UI interface
- `POST /dispatch` – Create agent dispatch for outbound calls
- `GET /agents` – List available agent configurations
- `GET /api/agents` – API endpoint for agent list
- `POST /api/login` – User authentication
- `POST /api/logout` – User logout
- `GET /api/transcripts` – Retrieve call transcripts
- `GET /health` – Comprehensive health check with agent status

---

## Deployment

### Docker Compose

The system runs as multiple services:

```yaml
services:
  agent-outbound:     # Handles UI-triggered outbound calls
  agent-inbound:      # Handles incoming German healthcare calls
  agent-inbound-en:   # Handles incoming English healthcare calls(still needs to be implemented)
  web-api:           # FastAPI web server and UI
```

### Environment Variables

Required environment variables (see `.env.example`):

**LiveKit Configuration:**
- `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`

**Azure Services:**
- `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`
- `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`
- `AZURE_OPENAI_DEPLOYMENT_NAME`, `AZURE_OPENAI_API_VERSION`

**SIP Configuration:**
- `SIP_OUTBOUND_TRUNK_ID`, `SIP_INBOUND_TRUNK_ID`

**MCP Webhooks:**
- `MCP_OUT_REALESTATE_WEBHOOK`
- `MCP_OUT_ITQUALIFICATION_WEBHOOK`
- `MCP_OUT_ENERGY_WEBHOOK`

**UI Authentication:**
- `UI_USER_NAME`, `UI_PASSWORD`

---

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Start web API/UI
uvicorn app:app --host 0.0.0.0 --port 8000

# Start outbound agent worker (separate terminal)
python outbound_agent.py

# Start inbound healthcare agents (separate terminals)
python inbound_agent.py        # German
python inbound_en_agent.py     # English
```

---

## Agent Configuration

### Adding New Outbound Agents

1. Create a new YAML file in `outbound_configs/`
2. Follow the existing structure with required fields:
   - `name`: Agent display name
   - `language`: Language code (e.g., "en-US", "de-DE")
   - `greeting`: Initial greeting message
   - `models`: STT, TTS, and LLM configuration
   - `instructions`: Agent behavior instructions (markdown)

### Inbound Agent Configuration

Inbound agents are configured via:
- YAML files in `inbound_configs/`
- Hardcoded healthcare-specific logic in agent files
- MCP tool integration for appointment management

---

## MCP Integration

The Model Context Protocol (MCP) integration provides:
- **External Tool Execution**: Connect to external APIs and services
- **Advanced Conversation Management**: Context-aware tool selection
- **Webhook Integration**: Automated data flow to external systems
- **Extensible Architecture**: Easy addition of new tools and capabilities

---

## Monitoring & Logging

- **Structured Logging**: All events logged with timestamps and context
- **Call Transcripts**: Complete conversation records in `logs/transcripts/`
- **Performance Metrics**: System performance data in `logs/metrics/`
- **Real-time Streaming**: WebSocket-based log streaming via `log_streamer.py`
- **Health Monitoring**: Comprehensive health checks with agent status

---

## Security

- **No Public Agent Endpoints**: Agent workers only accessible via LiveKit
- **Environment-based Configuration**: All secrets managed via environment variables
- **Session Management**: Secure web UI authentication
- **Gitignore Protection**: Sensitive files automatically excluded from version control

---

## Troubleshooting

1. **Check Health Endpoint**: `GET /health` provides comprehensive system status
2. **Review Logs**: Check `logs/` directory for detailed error information
3. **Verify Configuration**: Ensure all YAML files have required fields
4. **Environment Variables**: Confirm all required environment variables are set
5. **Agent Status**: Use health endpoint to verify agent configurations loaded

---

## Support

- Review application logs in `logs/` directory
- Use `/health` endpoint for system diagnostics
- Monitor real-time logs via WebSocket streaming
- Contact development team for configuration assistance

---
