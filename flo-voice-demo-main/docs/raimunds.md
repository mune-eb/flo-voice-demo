# Raimund's LinkedIn Content Automation System

A comprehensive n8n-based automation system for LinkedIn content creation, management, and publishing. This system automates the entire content pipeline from trending topic research to final LinkedIn post publication.

## 📁 Project Structure

raimund/
├── Publishing.json                 # Workflow: Post Publishing 
├── Content_Generator.json          # Workflow: Content Generation
├── Subtopic_Generator.json         # Workflow: Subtopic Creation
└── Trending_Topics_Research.json   # Workflow: Topic Research


## 🎯 System Overview

This automation system consists of 4 interconnected n8n workflows that create a complete LinkedIn content pipeline:

1. **Trending Topics Research** → Finds relevant business themes
2. **Subtopic Generator** → Creates specific subtopics from themes  
3. **Content Generator** → Creates LinkedIn posts from subtopics
4. **Publishing** → Posts content to LinkedIn with media

## 🔄 Workflow Pipeline

```mermaid
graph TD
    A[Trending Topics Research] -->|8 themes daily| B[Manual Approval]
    B -->|Approved themes| C[Subtopic Generator]
    C -->|5 subtopics per theme| D[Manual Approval]
    D -->|Approved subtopics| E[Content Generator]
    E -->|3 posts per subtopic| F[Manual Review]
    F -->|Approved posts| G[Publishing]
    G --> H[LinkedIn Posted]
```

## 📊 Data Flow & Google Sheets Integration

The system uses a central Google Sheets document with multiple tabs:

- **Themes Sheet**: Stores trending topics
- **Subtopics Sheet** : Generated subtopics
- **Posts Sheet** : Final LinkedIn posts

### Status Flow
- `PENDING` → `APPROVED`/`REJECTED` → `DONE`

---

# 🚀 Detailed Workflow Documentation

## Workflow 1: Trending Topics Research

### 📋 Purpose and Objective
Automatically research and identify trending business topics specifically tailored for German self-employed professionals, IT consultants, and freelancers. The workflow generates 8 high-quality themes daily that address real business challenges and transformation opportunities.

### 🔄 Step-by-Step Execution Flow

1. **Schedule Trigger**: Activates daily at 8:00 AM
2. **AI Research Query**: Sends structured prompt to Perplexity AI via OpenRouter
3. **Content Processing**: Extracts and parses AI response into structured themes
4. **Data Validation**: Validates JSON format and creates fallback content if needed
5. **Sheet Integration**: Writes themes to Google Sheets with PENDING status
6. **Email Notification**: Sends summary email to mentor@raimundimo.com

### 📥 Required Inputs and Configurations

**API Credentials:**
- OpenRouter API key for Perplexity access
- Google Sheets OAuth2 for data writing
- Gmail OAuth2 for notifications

**Configuration Parameters:**
- **Model**: `perplexity/sonar`
- **Max Tokens**: 3000
- **Temperature**: 0.7
- **Target Audiences**: 3 specific groups (new freelancers, successful consultants, high earners)
- **Google Sheets Document ID**: `1Awlwavu6g6KoOFu8FOiVrO7UnnWxBtCYpJ7CjGu_8sA`

### 📤 Expected Outputs and Results

**Primary Output:**
- 8 trending themes per day written to Themes sheet
- Each theme includes: Theme ID, Title, Description, Status (PENDING)

**Email Notification:**
- HTML-formatted summary email
- Theme previews and approval links
- Sent to mentor@raimundimo.com

**Data Structure:**
```json
{
  "theme_id": "TH001-18-08",
  "theme_title": "Specific business theme",
  "description": "Detailed description",
  "trend_score": 5,
  "target_audience": "Selbstständige",
  "status": "PENDING"
}
```

### 🛠️ Error Handling Procedures

1. **JSON Parse Errors**: Automatic fallback theme creation with manual review flag
2. **API Failures**: Comprehensive logging with error details
3. **Sheet Write Errors**: Retry mechanism with error notifications
4. **Email Failures**: Non-blocking - workflow continues without email

**Error Recovery:**
- Fallback content generation if AI response fails
- Manual review flags for problematic content
- Detailed console logging for debugging

### 🔗 Dependencies

**External Services:**
- OpenRouter API (Perplexity access)
- Google Sheets API
- Gmail API

**Internal Dependencies:**
- None (entry point workflow)

**Data Dependencies:**
- Google Sheets document must exist
- Themes sheet must have correct column structure

### 💡 Usage Examples and Best Practices

**Best Practices:**
1. **Review Daily**: Check themes after generation
2. **Quality Control**: Approve 4-6 themes daily for optimal content flow
3. **Audience Alignment**: Ensure themes match target audience needs
4. **Trend Relevance**: Consider current business climate and seasonal factors


---

## Workflow 2: Subtopic Generator

### 📋 Purpose and Objective
Automatically generate 4-5 specific, actionable subtopics from each approved theme. These subtopics serve as the foundation for LinkedIn post creation, ensuring content is practical, engaging, and aligned with audience needs.

### 🔄 Step-by-Step Execution Flow

1. **Google Sheets Trigger**: Monitors Themes sheet for status changes (every 5 minutes)
2. **Filter Approved Themes**: Identifies themes with APPROVED status
3. **AI Subtopic Generation**: Uses GPT-5-Mini to create 4-5 subtopics per theme
4. **Content Processing**: Parses AI response and structures subtopic data
5. **Sheet Integration**: Writes subtopics to Subtopics sheet with PENDING status
6. **Theme Status Update**: Marks original theme as DONE
7. **Email Notification**: Sends subtopic summary to mentor@raimundimo.com

### 📥 Required Inputs and Configurations

**API Credentials:**
- OpenAI API key for GPT-5-Mini access
- Google Sheets OAuth2 (read/write)
- Google Sheets Trigger OAuth2
- Gmail OAuth2 for notifications

**Configuration Parameters:**
- **Model**: `gpt-5-mini-2025-08-07`
- **Trigger Frequency**: Every 5 minutes
- **Monitored Column**: Status in Themes sheet
- **Target Status**: APPROVED

**Input Data Structure:**
```json
{
  "theme_id": "TH001-18-08",
  "theme": "Theme title",
  "description": "Theme description",
  "status": "APPROVED"
}
```

### 📤 Expected Outputs and Results

**Primary Output:**
- 4-5 subtopics per approved theme
- Written to Subtopics sheet with PENDING status
- Each subtopic includes unique ID and content type classification

**Data Structure:**
```json
{
  "subtopic_id": "ST001-TH001-18-08",
  "theme_id": "TH001-18-08",
  "subtopic": "Specific actionable topic",
  "type": "Tutorial|Tipps|Case Study|Tools|Strategie",
  "status": "PENDING",
  "target_problem": "Problem addressed",
  "practical_value": "Concrete benefit"
}
```

**Email Notification:**
- HTML summary of generated subtopics
- Direct links to Google Sheets for approval
- Preview of subtopic content

### 🛠️ Error Handling Procedures

1. **No Approved Themes**: Silent completion (prevents email spam)
2. **AI Generation Failures**: Comprehensive error logging
3. **JSON Parse Errors**: Fallback subtopic creation
4. **Sheet Write Failures**: Retry mechanism with notifications

**Error Recovery:**
- Graceful handling of empty result sets
- Automatic retry for transient failures
- Manual review flags for problematic generations

### 🔗 Dependencies

**External Services:**
- OpenAI API (GPT-5-Mini)
- Google Sheets API
- Gmail API

**Internal Dependencies:**
- Workflow 1 (Trending Topics Research) must complete first
- Themes must be manually approved

**Data Dependencies:**
- Themes sheet with approved themes
- Subtopics sheet with correct column structure

### 💡 Usage Examples and Best Practices

**Best Practices:**
1. **Timely Approval**: Review and approve themes after generation
2. **Quality Assessment**: Ensure subtopics are specific and actionable
3. **Content Variety**: Approve mix of tutorial, tips, and strategy subtopics
4. **Audience Relevance**: Verify subtopics address real business challenges

---

## Workflow 3: Content Generator

### 📋 Purpose and Objective
Generate exactly 3 LinkedIn post variations for each approved subtopic, following Raimund Imo's authentic writing style. Each variation uses different formats (Story, Tips, Question) to maximize engagement and provide content variety.

### 🔄 Step-by-Step Execution Flow

1. **Google Sheets Trigger**: Monitors Subtopics sheet for status changes (every 5 minutes)
2. **Filter Approved Subtopics**: Identifies subtopics with APPROVED status
3. **AI Content Generation**: Uses GPT-5-Mini with detailed persona prompts
4. **Content Processing**: Parses AI response and creates exactly 3 post variations
5. **Content Cleaning**: Removes unwanted headers and formats content properly
6. **Sheet Integration**: Writes posts to Posts sheet with DRAFT status
7. **Subtopic Status Update**: Marks original subtopic as DONE
8. **Email Notification**: Sends content summary with post previews

### 📥 Required Inputs and Configurations

**API Credentials:**
- OpenAI API key for GPT-5-Mini access
- Google Sheets OAuth2 (read/write)
- Google Sheets Trigger OAuth2
- Gmail OAuth2 for notifications

**Configuration Parameters:**
- **Model**: `gpt-5-mini-2025-08-07`
- **Trigger Frequency**: Every 5 minutes
- **Monitored Column**: Status in Subtopics sheet
- **Target Status**: APPROVED
- **Posts Per Subtopic**: Exactly 3 variations

**Raimund Imo Writing Style Parameters:**
- **Tone**: Honest, grounded, authentic
- **Structure**: Hook (2 lines) → Core (3 sections) → Closing question
- **Language**: Du-form, no buzzwords, human imperfection
- **Format**: No bullet points, natural paragraphs
- **Hashtags**: Always includes #RaimundImo

### 📤 Expected Outputs and Results

**Primary Output:**
- Exactly 3 LinkedIn posts per approved subtopic
- Written to Posts sheet with DRAFT status
- Each post follows specific format variation

**Post Variations:**
1. **Variation A (Story)**: Personal narrative format
2. **Variation B (Tips)**: Practical advice format
3. **Variation C (Question)**: Engagement-focused format

**Data Structure:**
```json
{
  "post_id": "ST001-TH001-18-08-A (Story)",
  "subtopic_id": "ST001-TH001-18-08",
  "content": "Full LinkedIn post content with #RaimundImo",
  "status": "DRAFT",
  "timestamp": "2024-01-18T10:30:00Z"
}
```

**Email Notification:**
- HTML summary of generated posts
- Post previews and character counts
- Direct links to Posts sheet for review

### 🛠️ Error Handling Procedures

1. **No Approved Subtopics**: Silent completion to prevent spam
2. **AI Generation Failures**: Comprehensive error logging with fallback content
3. **Content Processing Errors**: Automatic content cleaning and validation
4. **Insufficient Posts**: Automatic duplication to ensure exactly 3 variations
5. **Sheet Write Failures**: Retry mechanism with error notifications

**Content Quality Assurance:**
- Automatic removal of unwanted AI-generated headers
- Validation of #RaimundImo hashtag presence
- Character count optimization for LinkedIn
- Format consistency checking

### 🔗 Dependencies

**External Services:**
- OpenAI API (GPT-5-Mini)
- Google Sheets API
- Gmail API

**Internal Dependencies:**
- Workflow 2 (Subtopic Generator) must complete first
- Subtopics must be manually approved

**Data Dependencies:**
- Subtopics sheet with approved subtopics
- Posts sheet with correct column structure
- Detailed persona and style guidelines

### 💡 Usage Examples and Best Practices

**Best Practices:**
1. **Regular Review**: Check generated posts within 2-4 hours
2. **Quality Control**: Ensure posts match Raimund's authentic voice
3. **Content Variety**: Approve mix of story, tips, and question formats
4. **Engagement Optimization**: Select posts with strong hooks and clear value
5. **Brand Consistency**: Verify #RaimundImo hashtag and tone alignment

**Content Review Checklist:**
- [ ] Authentic Raimund voice and tone
- [ ] Clear value proposition
- [ ] Engaging hook (first 2 lines)
- [ ] Practical, actionable content
- [ ] Natural closing question
- [ ] #RaimundImo hashtag present
- [ ] Appropriate length for LinkedIn


---

## Workflow 4: Publishing

### 📋 Purpose and Objective
Automatically publish approved LinkedIn posts according to a predefined schedule (Tuesday, Thursday, Saturday, Sunday at 9:00 AM). The workflow handles both text-only and media posts, processes Google Drive images, and provides comprehensive publishing confirmations.

### 🔄 Step-by-Step Execution Flow

1. **Schedule Trigger**: Activates on publishing days at 9:00 AM
2. **Read Approved Posts**: Queries Posts sheet for APPROVED status posts
3. **Select Oldest Post**: Sorts by timestamp and selects oldest approved post
4. **Media Processing Branch**:
   - **With Media**: Downloads Google Drive images, adds branded overlay
   - **Text Only**: Proceeds directly to LinkedIn posting
5. **LinkedIn Publishing**: Posts content with appropriate media handling
6. **Status Update**: Marks post as DONE in Google Sheets
7. **Confirmation Email**: Sends detailed publishing confirmation

### 📥 Required Inputs and Configurations

**API Credentials:**
- LinkedIn OAuth2 for post publishing
- Google Sheets OAuth2 (read/write)
- Gmail OAuth2 for notifications

**Configuration Parameters:**
- **Publishing Schedule**: Tuesday, Thursday, Saturday, Sunday at 9:00 AM
- **LinkedIn Person ID**: `hqWxQd8wcO`
- **Media Processing**: Automatic Google Drive link conversion
- **Brand Colors**: Background `#35fbba`, Text `#3e1480`
- **Font**: Comic Sans MS Bold for overlay text

**Media Processing Settings:**
- **Image Size**: 1000px width for thumbnails
- **Overlay Position**: Bottom section (825-1000px)
- **Text Positioning**: 40px from left, 875px from top
- **Line Length**: 30 characters maximum

### 📤 Expected Outputs and Results

**Primary Output:**
- Published LinkedIn post with content and optional media
- Updated post status to DONE in Google Sheets
- LinkedIn post URN for tracking

**Media Processing:**
- Automatic Google Drive image download
- Branded overlay with provocative text
- Optimized image sizing for LinkedIn

**Confirmation Data:**
```json
{
  "post_urn": "LinkedIn post URN",
  "subtopic_id": "ST001-TH001-18-08",
  "post_id": "ST001-TH001-18-08-A (Story)",
  "published_timestamp": "2024-01-18T09:00:00Z",
  "media_status": "With Media|Text Only|AI Generated Media"
}
```

**Email Confirmation:**
- HTML-formatted publishing confirmation
- Post content preview
- LinkedIn URN and media status
- Publishing timestamp

### 🛠️ Error Handling Procedures

1. **No Approved Posts**: Silent completion (no unnecessary notifications)
2. **LinkedIn API Failures**: Comprehensive error logging and retry logic
3. **Media Processing Errors**: Fallback to text-only posting
4. **Google Drive Access Issues**: Error logging with manual intervention flags
5. **Sheet Update Failures**: Retry mechanism to prevent duplicate posts

**Publishing Safety Measures:**
- Oldest-first selection prevents duplicate posting
- Status updates prevent re-posting same content
- Media fallback ensures posts always publish
- Comprehensive logging for troubleshooting

### 🔗 Dependencies

**External Services:**
- LinkedIn API for post publishing
- Google Sheets API for status management
- Google Drive API for media processing
- Gmail API for confirmations

**Internal Dependencies:**
- Workflow 3 (Content Generator) must complete first
- Posts must be manually approved
- Media files must be accessible via Google Drive

**Data Dependencies:**
- Posts sheet with approved posts
- Valid LinkedIn OAuth2 connection
- Accessible Google Drive media files

### 💡 Usage Examples and Best Practices

**Best Practices:**
1. **Content Pipeline**: Maintain 5-10 approved posts in queue
2. **Media Optimization**: Use high-quality images with clear provocative text
3. **Scheduling Awareness**: Approve posts 24-48 hours before publishing
4. **Performance Monitoring**: Track LinkedIn engagement metrics manually
5. **Content Variety**: Mix text-only and media posts for optimal engagement

**Publishing Schedule Optimization:**
- **Tuesday 9:00 AM**: Start-of-week business content
- **Thursday 9:00 AM**: Mid-week practical tips
- **Saturday 9:00 AM**: Weekend reflection content
- **Sunday 9:00 AM**: Week preparation and strategy

**Media Guidelines:**
- Use Google Drive links in format: `https://drive.google.com/file/d/FILE_ID/view`
- Ensure images are high resolution (minimum 1000px width)
- Keep provocative text under 60 characters
- Use brand-consistent colors and fonts


---

# 🔧 System Configuration & Maintenance

## ⚙️ Required Credentials and Setup

### Google Services
- **Google Sheets OAuth2**: Read/write access to main spreadsheet
- **Google Sheets Trigger OAuth2**: Real-time trigger monitoring
- **Gmail OAuth2**: Email notifications and confirmations
- **Google Drive API**: Media file access and processing

### AI Services
- **OpenAI API**: GPT-5-Mini for content and subtopic generation
- **OpenRouter API**: Perplexity access for trend research

### Social Media
- **LinkedIn OAuth2**: Post publishing and media sharing

### Google Sheets Configuration
- **Document ID**: `1Awlwavu6g6KoOFu8FOiVrO7UnnWxBtCYpJ7CjGu_8sA`
- **Main URL**: https://docs.google.com/spreadsheets/d/1Awlwavu6g6KoOFu8FOiVrO7UnnWxBtCYpJ7CjGu_8sA/
- **Required Sheets**: Themes, Subtopics, Posts

## 📅 Automation Schedule

| Time | Day | Workflow | Action |
|------|-----|----------|--------|
| 8:00 AM | Daily | Trending Topics Research | Generate 8 new themes |
| Every 5 min | All | Subtopic Generator | Monitor theme approvals |
| Every 5 min | All | Content Generator | Monitor subtopic approvals |
| 9:00 AM | Tue, Thu, Sat, Sun | Publishing | Post to LinkedIn |

## 🎛️ Manual Approval Workflow

### 1. Daily Theme Review (8:30 AM)
- Check email notification for new themes
- Review 8 generated themes in Themes sheet
- Approve 4-6 relevant themes (change status to APPROVED)
- Reject irrelevant themes (change status to REJECTED)

### 2. Subtopic Review (As Generated)
- Monitor email notifications for new subtopics
- Review generated subtopics in Subtopics sheet
- Approve 3-4 subtopics per theme (change status to APPROVED)
- Focus on actionable, practical subtopics

### 3. Content Review (As Generated)
- Review generated posts in Posts sheet
- Approve 1-2 posts per subtopic (change status to APPROVED)
- Ensure content matches Raimund's voice and brand
- Maintain 5-10 approved posts in publishing queue

## 🔍 Monitoring and Troubleshooting

### Key Performance Indicators
- **Theme Generation**: 8 themes daily
- **Subtopic Creation**: 4-5 per approved theme
- **Content Generation**: 3 posts per approved subtopic
- **Publishing Frequency**: 4 posts per week
- **Approval Rates**: Track theme/subtopic/post approval percentages

## 📧 Email Notification System

All workflows send detailed HTML email notifications to: mentor@raimundimo.com

### Notification Types:
1. **Theme Generation**: Daily summary of 8 new themes with approval links
2. **Subtopic Creation**: Overview when subtopics are ready for review
3. **Content Ready**: Notification when posts are generated with previews
4. **Publishing Confirmation**: Detailed confirmation after LinkedIn posting

### Email Content Structure:
- **Subject Line**: Clear action required or status update
- **HTML Formatting**: Professional layout with brand colors
- **Direct Links**: Quick access to Google Sheets for approvals
- **Content Previews**: Sufficient detail for quick decision-making
- **Metadata**: Timestamps, counts, and status information

## 🎯 Content Strategy Guidelines

### Target Audience Segments
1. **Group A**: New freelancers seeking clients and business structure
2. **Group B**: Successful consultants (€100k+ revenue) lacking time freedom
3. **Group C**: High earners considering GmbH conversion and tax optimization

### Content Themes and Focus Areas
- Business structure and legal entity optimization
- Mindset shifts from freelancer to entrepreneur
- Time management and delegation strategies
- Tax optimization and financial planning
- Client acquisition and retention
- Personal development for business growth
- Work-life balance and freedom creation

### Writing Style Guidelines
- **Authenticity**: Personal stories and real experiences
- **Practicality**: Actionable advice with concrete steps
- **Empathy**: Deep understanding of self-employed challenges
- **Clarity**: Simple language avoiding business jargon
- **Engagement**: Thought-provoking questions and discussions
- **Consistency**: Always include #RaimundImo hashtag
---