## Overview

This documentation provides comprehensive information about N8N workflow automations across multiple business domains including healthcare, real estate, energy, IT qualification, and customer support available in the n8n account. Each workflow is designed to automate specific business processes from lead generation to end-of-call reporting.

### Workflow Directory Structure

n8n-workflows/
├── IT_qualification_agent/
│   └── IT qualification voice agent MCP workflow
├── MCP_outbound_realestate/
│   └── Real estate voice agent MCP workflow
├── MCP_inbound_healthcare/
│   └── Healthcare voice agent MCP workflow
├── shared/
│   └── N8N backups workflow
├── flo/
│   ├── Client call trigger (Variation 1)
│   └── Client call trigger (Variation 2)
├── realestate/
│   ├── Call trigger workflow
│   └── End of call report
├── thore/
│   ├── Sales assistant call trigger workflow
│   ├── Sales assistant end of call report
│   ├── Calendar event scheduling workflow
│   └── Customer support end of call report
├── jobstar/
│   ├── Call trigger workflow
│   └── MCP workflow
├── FCA/ (tansel)
│   ├── Chatbot workflow
│   ├── End of call (EOC) report
│   └── Pinecone vector database workflow
├── energy/
│   ├── Call trigger workflow
│   ├── MCP workflow
│   └── End of call report
├── achime/
│   ├── Sales assistant call trigger workflow
│   ├── Sales assistant end of call report
│   ├── Webinar call trigger workflow
│   └── Webinar end of call report
├── raimund/
│   ├── Content_Generator.json
│   ├── Publishing.json
│   ├── Subtopic_Generator.json
│   └── Trending_Topics_Research.json
├── photobox/
│   ├── calling.json
│   └── sending_email.json
└── healthcare/
    ├── Inbound call trigger workflow
    ├── Availability checking workflow
    ├── Inbound end of call report
    └── Outbound reminder workflow

---

## System Management & Infrastructure

### 🔧 N8N System Management & Backup

#### Data Storage & Security
- **Primary Storage**: All credentials and workflows stored in PostgreSQL database (encrypted format)
- **Self-Hosted Instance**: N8N hosted on our infrastructure for complete control and security
- **Credential Management**: N8N login credentials securely stored in the credentials channel

#### Backup Strategy
- **Primary Backup**: PostgreSQL database backups (encrypted format)
- **Secondary Backup**: GitHub repository `n8n-WF-backups` contains all workflow backups
- **Backup Workflow Location**: Automated backup workflows in the `shared/` folder
- **Backup Triggers**: 
  - Manual backup when notifications appear in N8N dashboard
  - Automated backup via pulling latest images and redeploying

#### System Maintenance
- **Updates**: Pull latest N8N images and redeploy when dashboard notifications indicate updates
- **Monitoring**: Dashboard notifications indicate when maintenance is needed
- **Execution Tracking**: All workflow executions monitored and reviewed individually

#### API Access
- **Automation API**: Accessible through N8N settings for programmatic workflow management
- **Integration**: API endpoints available for external system integrations

#### Security Considerations
- **Encrypted Storage**: All sensitive data stored in encrypted format in PostgreSQL
- **Access Control**: Credentials managed through secure channels
- **Version Control**: Workflow versions tracked through both database and GitHub backups

### N8N Backup Workflow

#### `n8n_backups.json`
**Purpose**: Automated backup system for n8n workflows to GitHub repository with version control and change detection

**Key Features**:
- Scheduled automatic backups of all n8n workflows
- GitHub integration for version control and storage
- Change detection to avoid unnecessary updates
- File creation and update operations based on workflow existence
- Loop processing for handling multiple workflows

**Main Nodes**:
- **Schedule Trigger**: Initiates backup process on regular intervals
- **GitHub Variables**: Sets repository configuration (owner: aifuturefrontiers, repo: n8n-WF-backups, path: workflows/)
- **n8n API**: Retrieves all workflows from n8n instance
- **Loop Over Items**: Processes each workflow individually
- **GitHub Get File**: Checks if workflow file already exists in repository
- **Workflow Exist Check**: Determines if file exists or needs creation
- **Code Processing**: Converts and prepares workflow data for comparison
- **Workflow Update Check**: Compares current workflow with existing file content
- **Create File**: Creates new workflow file in GitHub repository
- **Update File**: Updates existing workflow file when changes detected
- **Discord Notification**: Sends backup completion notifications (disabled)

---

## Workflow Categories

### Core Workflow Types

1. **Call Trigger Workflows**: Initiate outbound calls to leads/customers
2. **End-of-Call (EOC) Reports**: Process call completion data and extract insights
3. **MCP Workflows**: Model Context Protocol integrations for AI tool orchestration
4. **Appointment Scheduling**: Calendar integration and booking management
5. **Email Automation**: Automated email campaigns and follow-ups
6. **Data Processing**: Lead qualification and customer data extraction

---

## Industry-Specific Workflows

### 📘 Healthcare Workflows

#### 1. `checking availability.json`
**Purpose**: Handles checking appointment slot availability in Google Calendar and provides alternative suggestions

**Key Features**:
- Accepts incoming webhook requests with `starttime` and `timezone`
- Calculates 30-minute slots and checks conflicts in Google Calendar
- Returns availability confirmation or up to 2 alternative slots
- Business hours validation (9 AM–6 PM, 15-minute intervals)

**Main Nodes**:
- `Webhook1` → Entry point for requests
- `Process Time` → Converts request time into calendar-compatible format
- `Check Availability` → Compares requested slot with Google Calendar events
- `Generate Suggestions` → Creates fallback slots
- `Filter Available Suggestions` → Ensures suggestions don't overlap with other events
- `Available Response` & `Suggestions Response` → Sends final structured JSON response

#### 2. `healthcare_inbound_booking.json`
**Purpose**: Manages inbound voice-based appointment booking with patients

**Supported Actions**:
1. **check** – Validate if a slot is available
2. **book** – Book an appointment
3. **suggest** – Provide available appointment slots

**Key Features**:
- Natural language parsing of date/time (e.g., "tomorrow at 10 AM")
- Validates practice hours (Mon–Fri, 8 AM–12 PM, Tue/Thu also 2–5 PM)
- Prevents booking on weekends or in the past
- Auto-suggests slots if requested time is invalid/unavailable
- Returns voice-friendly responses optimized for patient interaction

**Main Nodes**:
- `Voice Appointment Webhook1` → Handles patient voice input
- `Validate Voice Input1` → Ensures required fields (name, date, time) are valid
- `Check Hours & Suggest Slots1` → Validates against practice hours & suggests alternatives
- `Check Calendar Availability1` → Confirms availability in Google Calendar
- `Is Valid?1`, `Hours OK?2` → Decision-making nodes for input validation

#### 3. `healthcare_inbound_EOC_report.json`
**Purpose**: Generates End-of-Call (EOC) structured reports for inbound patient calls

**Key Features**:
- Extracts structured patient information from call summaries using AI:
  - Patient First & Last Name
  - Date of Birth
  - Insurance details
  - Urgency level (Red/Orange/Yellow/Green)
  - Handoff target (Emergency, Reception, Doctor, etc.)
  - Call Summary (mandatory narrative + important info bullets)
- Enforces strict extraction rules (no assumptions, preserves exact patient wording)
- Logs all extracted data into Google Sheets under `healthcare_inbound` sheet

**Main Nodes**:
- `Webhook` → Receives call transcript/summary input
- AI-powered extraction node → Structures conversation into JSON fields
- `Google Sheets` → Appends extracted data into healthcare database

#### 4. `healthcare_outbound.json`
**Purpose**: Handles outbound calls to patients for appointment confirmation or rescheduling

**Key Features**:
- Retrieves next-day appointments from Google Calendar
- Extracts patient details (name, phone, reason, language, start/end time)
- Triggers outbound calls via VAPI API
- Dynamically selects voice assistant in German or English
- Provides empathetic, human-like confirmation/rescheduling conversations
- Handles various patient responses:
  - ✅ Confirm → Reminds to bring documents
  - ❌ Cancel → Suggests alternative times
  - 🤔 Maybe/Uncertain → Offers callbacks or alternative slots
- Uses OpenAI (GPT-4o-mini) for reasoning and Cartesia voice synthesis

**Main Nodes**:
- `Manual Trigger` → Starts test workflow
- `Google Calendar` → Fetches upcoming appointments
- `data extraction` → AI extracts structured patient data from event description
- `Switch1` → Routes calls by language (German/English)
- `HTTP Request1` → Initiates outbound patient call via VAPI API
- `assistant (German)` & `assistant (English)` → Voice agent configuration

#### 5. MCP Inbound Healthcare
**Purpose**: Provides healthcare appointment management automation through voice-triggered workflows

**Key Features**:
- Voice-triggered automation via MCP Server integration
- Appointment scheduling with Google Calendar integration
- Availability checking for appointment slots
- Email communication through Gmail integration
- Real-time date/time processing for scheduling operations

**Main Nodes**:
- **MCP Server Trigger** - Initiates workflow through voice/AI interactions
- **Scheduling_appointment** - Creates calendar appointments with Google Meet integration
- **check_availability** - Retrieves busy time slots from Google Calendar
- **Send_mail** - Sends email notifications (currently disabled)
- **current_time** - Provides current date and time for scheduling operations

### 🏢 Real Estate Workflows

#### 1. `Real_estate_trigger.json`
**Purpose**: Automated real estate lead qualification system that initiates outbound calls

**Key Features**:
- Retrieves uncalled leads from Google Sheets database
- Configures AI assistant with German language real estate qualification script
- Initiates outbound calls via VAPI API
- Supports both German and English language configurations
- Includes comprehensive property data collection workflow

**Main Nodes**:
- **Manual Trigger**: Initiates workflow execution
- **Google Sheets**: Reads lead data from "Realty" sheet, filtering for uncalled prospects
- **Edit Fields**: Sets API credentials and phone configuration
- **German/English Assistant Config**: Defines AI agent behavior and conversation flow
- **HTTP Request**: Makes outbound calls through VAPI API
- **Loop Over Items**: Processes multiple leads sequentially

#### 2. `Realty_EOC_report.json`
**Purpose**: Processes end-of-call reports from real estate qualification calls

**Key Features**:
- Receives webhook data from completed voice calls
- Extracts structured data from call transcripts and analysis
- Updates Google Sheets with property details and contact information
- Routes leads based on interest level (positive/negative conclusions)
- Maintains call status tracking for follow-up processes

**Main Nodes**:
- **Webhook**: Receives POST requests with call completion data
- **Google Sheets (Update)**: Updates lead records with collected property and contact information
- **Switch**: Routes workflow based on prospect interest level
- **Data Processing Nodes**: Extract and format structured data from call analysis
- **Conditional Logic**: Handles different call outcomes and data validation

#### 3. MCP Outbound Real Estate
**Purpose**: Automated real estate lead qualification and appointment management system

**Key Features**:
- Calendar Integration: Automated appointment booking and availability checking
- Email Communication: Automated email notifications and follow-ups
- Real-time Processing: MCP (Model Context Protocol) server trigger for instant responses
- Date/Time Management: Current date and time handling for scheduling operations

**Main Nodes**:
1. **MCP Server Trigger** - Entry point that receives and processes incoming requests via SSE (Server-Sent Events)
2. **booking_appointment** - Google Calendar tool for creating new appointments with meeting details
3. **checking_availability** - Google Calendar tool for retrieving available time slots
4. **send_mail** - Gmail tool for sending automated email communications
5. **current_date_time** - Date/time utility for timestamp operations

### ⚡ Energy Workflows

#### 1. `Energy_trigger.json`
**Purpose**: Initiates outbound calls for energy savings consultation

**Key Features**:
- German-language energy consultation agent
- Comprehensive energy data collection
- VAPI.ai integration with specialized voice agent

**Main Nodes**:
- **Manual Trigger**: Starts energy consultation campaign
- **Google Sheets**: Filters "V2 Leads" where "Lead Called (yes/no)" = "no"
- **Set Fields**: Configures API key, phone ID, and server URL
- **German Agent Configuration**: Detailed assistant setup with:
  - Voice: Cartesia Sonic-2 model
  - AI Model: GPT-4.1-mini
  - Language: German (Emma, AI assistant)
  - Transcriber: Deepgram Nova-2
  - Background: Office environment
  - Max Duration: 900 seconds
- **HTTP Request**: POST to `https://api.vapi.ai/call`

#### 2. `Energy_EOC_report.json`
**Purpose**: Processes energy consultation call reports

**Key Features**:
- Structured energy data extraction
- Interest-based call routing
- Comprehensive energy profile building

**Main Nodes**:
- **Webhook**: Receives call completion data
- **Switch**: Routes based on interest level ("concludes positively" or "concludes negatively")
- **Google Sheets Update**: Updates "V2 Leads" in "energy sector database" with:
  - Phone number (formatted without +)
  - Call status ("yes")
  - Current electricity consumption
  - Price per kilowatt-hour
  - Basic price structure
  - Monthly installment amount
  - Current energy supplier
  - Interest level (yes/no)
  - Call summary
  - Unsuccessful attempts counter

#### 3. `Energy_MCP.json`
**Purpose**: MCP (Model Context Protocol) server integration

**Key Features**:
- MCP Server Trigger for external integrations
- Date & Time processing
- Protocol-based communication handling

**Main Nodes**:
- **MCP Server Trigger**: Handles incoming MCP protocol requests
- **Date & Time**: Processes temporal data for scheduling and logging

### 💼 IT Qualification Workflows

#### IT Qualification MCP
**Purpose**: IT qualification system using MCP integration for real-time server-side event handling

**Key Features**:
- MCP Server Integration: Real-time server-side event handling
- Date & Time Processing: Temporal data capabilities for qualification workflows
- Active Workflow State: Configured for continuous operation with execution order v1
- Tool Chain Connection: Establishes AI tool connections between components

**Main Nodes**:
1. **MCP Server Trigger** (`@n8n/n8n-nodes-langchain.mcpTrigger`)
   - Primary entry point for the workflow
   - Handles server-side events via webhook
   - Webhook ID: `a9317b23-dbad-49d4-a0e8-5bce0fd26135`

2. **Date & Time** (`n8n-nodes-base.dateTimeTool`)
   - Provides temporal functionality
   - Connected as an AI tool to the MCP Server Trigger
   - Supports qualification time-based operations

### 🎯 Achime Workflows

#### 1. `Achim_UC2_Trigger.json`
**Purpose**: Handles outbound call triggering for IT qualification leads

**Key Features**:
- Retrieves leads from Google Sheets with filter for "Lead Called (yes/no)" = "no"
- Connects to energy sector database for lead management
- Triggers outbound calls via VAPI API integration
- Manages call scheduling and lead status tracking
- Supports automated lead qualification workflows

**Main Nodes**:
- `When clicking 'Test workflow'` → Manual trigger for testing
- `Google Sheets` → Fetches uncalled leads from energy sector database
- Lead processing nodes → Prepare data for outbound calls
- VAPI integration → Initiates voice agent calls

#### 2. `Achim_UC2_EOC_report.json`
**Purpose**: Generates End-of-Call (EOC) structured reports for IT qualification calls

**Key Features**:
- Extracts structured business information from call summaries using AI:
  - Manufacturer/Vendor details (Hersteller)
  - Customer types/sectors served (Kunden)
  - Customer count (Kundenanzahl)
  - Device count (Geräte)
  - Employee count (Mitarbeiter)
  - Security/Firewall solutions (Sicherheit)
  - Project business involvement (Projekte)
  - Zyxel presentation interest (Boolean)
  - Call summary with key facts
- Enforces strict extraction rules (no assumptions, preserves exact customer wording)
- Uses OpenAI GPT-4.1-mini for intelligent data extraction
- Logs all extracted data into structured databases

**Main Nodes**:
- `Webhook` → Receives call transcript/summary input
- `Information Extractor1` → AI-powered extraction with detailed schema
- Database integration → Stores structured call intelligence

#### 3. `Webinar_Call_Sheet_Creator.json`
**Purpose**: Manages webinar invitation campaign creation by matching client interests

**Key Features**:
- Retrieves webinar data from Google Sheets (status = "Not sent")
- Fetches client database with interest and sector information
- Smart matching algorithm:
  - Matches webinar interest with customer interest
  - Matches webinar sector with customer sector
  - Uses OR logic for flexible matching
- Batch processing for efficient campaign management
- Form-based webinar creation with fields:
  - Webinar Title, Speaker, Date, Time
  - Webinar Sector and Interest Overview
  - Invitation link
  - Auto-status setting ("Not sent")
- Updates campaign status and client records
- Generates targeted call sheets for sales teams

**Main Nodes**:
- `Webinar Data` → Fetches pending webinars from Google Sheets
- `Client Data` → Retrieves client database with interests
- `Loop Over Items` → Batch processes webinar campaigns
- `Merge` → Combines webinar and client data
- `Filtered Interest` → Smart matching logic for targeting
- `On form submission` → Form-based webinar creation interface
- Multiple Google Sheets nodes → Updates campaign and client status

#### 4. `Webinar_Trigger.json`
**Purpose**: Handles outbound webinar invitation calls using AI voice agents

**Key Features**:
- Retrieves client details and webinar information
- Multi-language support (German/English)
- Dynamic voice assistant selection based on client language preference
- VAPI API integration for outbound calls
- Personalized invitation conversations with:
  - Webinar details presentation
  - Interest qualification
  - Scheduling assistance
  - Follow-up coordination
- Empathetic conversation handling:
  - ✅ Interested → Provides webinar details and registration
  - ❌ Not interested → Polite closure with future opportunities
  - 🤔 Maybe/Uncertain → Offers more information or callbacks
- Uses OpenAI (GPT-4o-mini) for reasoning and Cartesia voice synthesis

**Main Nodes**:
- `When clicking 'Test workflow'` → Manual trigger for testing
- Client data retrieval → Fetches target client information
- Language routing → Selects appropriate voice assistant
- `HTTP Request` → Initiates outbound call via VAPI API
- Assistant configuration → German and English voice agent setup

#### 5. `Webinar_EOC_Report.json`
**Purpose**: Generates End-of-Call (EOC) reports for webinar invitation calls

**Key Features**:
- Receives call completion webhooks from VAPI
- 3-second wait for call data processing
- Call status filtering (Positive/Inconclusive outcomes)
- Multi-language email follow-up:
  - English webinar invitations
  - German webinar invitations
  - Personalized email content with webinar details

**Main Nodes**:
- `Webhook` → Receives call completion notifications
- `Wait` → 3-second processing delay
- `HTTP Request` → Retrieves detailed call information from VAPI
- `Filter` → Processes positive/inconclusive call outcomes
- `get call report` → Fetches existing call data
- `Switch` → Routes by language (English/German)
- `Send Email English` & `Send Email German` → Automated follow-up emails
- `update call reports` → Logs call outcomes
- `update client history` → Maintains customer interaction memory

### 👥 Thore Workflows

#### 1. `Scheduling_calendar_events.json`
**Purpose**: Automate calendar event scheduling and booking confirmations for voice agent interactions

**Key Features**:
- Processes tool-call messages from voice agents
- Extracts customer information and meeting details from conversations
- Handles booking confirmations and alternative time suggestions
- Provides availability checking and scheduling responses

**Main Nodes**:
- **Webhook (Createbooking1)**: Receives POST requests for booking operations
- **If1**: Filters messages by type (tool-calls)
- **Information Extractor1**: Extracts customer data (name, email, meeting time, reason, alternatives)
- **Switch**: Routes based on availability status (Available/Unavailable/Suggestions)
- **Split Out**: Processes OpenAI formatted messages
- **Aggregate**: Combines conversation data
- **Respond to Webhook**: Returns booking results to caller

#### 2. `Thore_Sales_assistant_Trigger.json`
**Purpose**: Trigger outbound sales calls using VAPI AI assistant for lead qualification

**Key Features**:
- Reads leads from Google Sheets (BTL sheet)
- Filters uncalled leads (LEAD_CALLED = "no")
- Supports multilingual agents (German/English)
- Initiates automated voice calls via VAPI API

**Main Nodes**:
- **Manual Trigger**: Starts the workflow execution
- **Google Sheets**: Retrieves lead data from spreadsheet
- **Switch1**: Routes based on agent language preference
- **Edit Fields2**: Sets API credentials and configuration
- **HTTP Request1**: Makes VAPI API calls to initiate outbound calls

#### 3. `Thore_customer_support_EOC_report.json`
**Purpose**: Process end-of-call reports from customer support interactions

**Key Features**:
- Captures end-of-call reports from voice agents
- Extracts customer information and call summaries
- Logs interaction data to Google Sheets for reporting
- Processes conversation transcripts for structured data extraction

**Main Nodes**:
- **Webhook**: Receives end-of-call report data
- **If**: Filters for "end-of-call-report" message types
- **Split Out**: Processes OpenAI formatted conversation messages
- **Information Extractor1**: Extracts customer name, summary, and timestamp
- **Google Sheets**: Appends call data to Thore_UC1 sheet
- **DeepSeek Chat Model**: AI model for information processing

#### 4. `thore_sales_assistant_report.json`
**Purpose**: Process and update sales call reports with extracted lead qualification data

**Key Features**:
- Updates Google Sheets with call outcomes and lead information
- Extracts detailed customer data including industry and challenges
- Marks leads as called (LEAD_CALLED = "yes")
- Processes conversation transcripts for comprehensive lead qualification

**Main Nodes**:
- **Webhook**: Receives sales call completion data
- **Split Out**: Processes OpenAI formatted conversation messages
- **Information Extractor1**: Extracts name, industry, major challenges, summary, and timestamp
- **Google Sheets**: Updates BTL sheet with call results and lead qualification data
- **Aggregate**: Combines conversation data for processing

### 🏢 FCA (First Class Agentur) Workflows

#### 1. `Chatbot Tansel.json`
**Purpose**: German-language customer support chatbot with knowledge base integration

**Key Features**:
- AI-powered customer support in German
- Vector store knowledge base integration
- Session-based memory management
- Company-specific information responses

**Main Nodes**:
- **Chat Trigger**: Initiates conversations with welcome message
- **AI Agent**: Core chatbot logic with company-specific prompts
- **OpenAI Chat Model**: GPT-4.1-mini for natural language processing
- **Simple Memory**: Session-based conversation memory
- **Vector Store Tool**: Knowledge base query functionality
- **Pinecone Vector Store**: Document storage and retrieval
- **Embeddings OpenAI**: Text embedding for semantic search

#### 2. `Creating vector indexes.json`
**Purpose**: Automated document processing and vector index creation for knowledge base

**Key Features**:
- Google Drive file monitoring
- Automatic document processing
- Vector embedding generation
- Pinecone index management

**Main Nodes**:
- **Google Drive File Created/Updated**: Monitors FCA folder for new/updated files
- **Download File From Google Drive**: Retrieves documents for processing
- **Default Data Loader**: Processes binary document data
- **Recursive Character Text Splitter**: Chunks documents for embedding
- **Embeddings OpenAI**: Generates vector embeddings
- **Pinecone Vector Store**: Stores processed documents in vector database

#### 3. `FCA_EOC_report.json`
**Purpose**: End-of-call report processing for First Class Agentur customer interactions

**Key Features**:
- Webhook-triggered call data processing
- AI-powered information extraction
- Google Sheets integration for data storage
- Structured customer interaction logging

**Main Nodes**:
- **Webhook**: Receives call completion data
- **Split Out**: Processes message format data
- **Last Messages**: Limits conversation history
- **Aggregate**: Combines conversation data
- **Information Extractor**: AI extraction of customer details and call summary
- **Wait**: Processing delay
- **Google Sheets**: Appends extracted data to FCA sheet

#### 4. `Tansel_chatbot.json`
**Purpose**: Interactive chatbot interface for First Class Agentur customer service

**Key Features**:
- Real-time chat interface
- Knowledge base integration
- German language support
- Company information assistance

**Main Nodes**:
- **Chat Trigger**: Public chat interface with German welcome message
- **AI Agent**: Customer support agent with company-specific knowledge
- **OpenAI Chat Models**: GPT-4.1-mini for chat processing and knowledge queries
- **Simple Memory**: Session management for conversation continuity
- **Vector Store Tool**: Knowledge base search functionality
- **Pinecone Vector Store**: Company knowledge repository
- **Embeddings OpenAI**: Semantic search capabilities

### 🌟 Jobstar Workflows

#### 1. `Jobstar_trigger.json`
**Purpose**: Automated outbound call triggering system for Jobstar leads

**Key Features**:
- Google Sheets integration for lead management
- Multi-language agent support (German/English)
- Batch processing of uncalled leads
- VAPI API integration for call initiation
- Language-based agent routing

**Main Nodes**:
- **Manual Trigger**: Initiates the workflow execution
- **Google Sheets**: Retrieves uncalled leads from "Jobstar" sheet
- **Loop Over Items**: Processes leads in batches
- **Edit Fields**: Sets API credentials and server configuration
- **Switch**: Routes based on agent language (German/English)
- **German/English**: Language-specific assistant configuration nodes
- **HTTP Request**: Makes POST calls to VAPI API for call initiation

#### 2. `MCP_jobstar.json`
**Purpose**: MCP (Model Context Protocol) server for Jobstar appointment scheduling

**Key Features**:
- Calendar appointment scheduling
- Email communication capabilities
- Availability checking integration
- AI-powered tool orchestration
- Google services integration

**Main Nodes**:
- **MCP Server Trigger**: Webhook endpoint for MCP protocol communication
- **Google Calendar**: Creates appointments with Meet conference links
- **Gmail**: Sends emails with CC to admin
- **Checking Availability**: Workflow tool for appointment time validation

### 📸 Photobox Workflows

#### 1. `calling.json`
**Purpose**: Automated outbound calling system for Photobox sales

**Key Features**:
- Google Sheets integration for lead filtering
- Multi-language agent routing (German/English)
- VAPI API integration for voice calls
- Batch processing of leads

**Main Nodes**:
- Manual Trigger
- Google Sheets (filter by "called" = "no")
- Loop Over Items
- Edit Fields (API key and phone ID setup)
- Switch (language routing)
- German/English (assistant configuration)
- HTTP Request (VAPI call dispatch)

#### 2. `sending_email.json`
**Purpose**: Automated email sending system for Photobox customers

**Key Features**:
- Google Sheets lead filtering
- AI-powered email composition
- Automated status tracking
- Gmail integration

**Main Nodes**:
- Manual Trigger
- Google Sheets (filter by "Sent_email" = "no")
- AI Agent
- OpenAI Chat Model
- Gmail (email sending)
- Google Sheets (status update)

### 🎯 Flo Workflows

#### 1. `call_trigger.json`
**Purpose**: Simple outbound call dispatcher for insurance consultation services

**Key Features**:
- Manual workflow execution
- Direct API integration with voice dispatch service
- Response processing and status checking
- Success/error handling with logging

**Main Nodes**:
- **Manual Trigger**: Initiates workflow execution
- **API Server Input**: HTTP POST request to voice dispatch endpoint
- **Process Response**: JavaScript code for API response analysis and logging
- **Check Success**: Conditional logic to verify call dispatch status
- **Success/Error Message**: Status-specific response handling nodes

#### 2. `calls.json`
**Purpose**: Comprehensive appointment scheduling system for insurance consultations

**Key Features**:
- Dynamic customer data processing
- Multi-language support (Du/Sie forms in German)
- Intelligent appointment slot management
- Personalized greeting and instruction generation
- Integration with external workflow triggers

**Main Nodes**:
- **Manual Trigger**: Test workflow execution
- **Execute Workflow Trigger**: External workflow integration
- **Edit Fields**: Customer data field mapping and configuration
- **Build Dynamic Prompt**: Complex JavaScript logic for personalized call scripts
- **Call Clerk Agent API**: HTTP request to voice dispatch service
- **Process Response**: API response handling and logging
- **Check Success**: Status verification logic
- **Success/Error Message**: Response status handling

#### 3. `test-flo.json`
**Purpose**: Voice agent processing pipeline with LLM integration

**Key Features**:
- Webhook-triggered voice processing
- LLM (Large Language Model) integration
- Text-to-Speech (TTS) conversion
- PostgreSQL conversation logging
- Error handling with Slack notifications
- WebSocket audio streaming

**Main Nodes**:
- **Webhook Trigger**: Receives voice agent requests
- **Set Variables**: Initializes conversation parameters
- **LLM Request**: Processes user input through language model
- **Check LLM Error**: Error detection and routing
- **Set Error Values/Extract LLM Response**: Response processing branches
- **TTS Request**: Converts text responses to speech
- **Extract TTS Response**: Processes audio generation results
- **Send Audio to WebSocket**: Streams audio to client
- **Log to PostgreSQL**: Stores conversation data
- **Success/Error Response**: Webhook response handling
- **Slack Error Notification**: Error alerting system

### 📝 Raimund Content Workflows

#### Content Generation Suite
**Purpose**: Automated content creation and publishing system

**Workflows**:
- `Content_Generator.json` - Automated content creation
- `Publishing.json` - Content publishing automation
- `Subtopic_Generator.json` - Subtopic research and generation
- `Trending_Topics_Research.json` - Trend analysis and topic discovery

---