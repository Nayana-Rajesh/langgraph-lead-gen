# 🤖 LangGraph Prospect-to-Lead Workflow

An autonomous AI-powered lead generation system that discovers, enriches, scores, and contacts B2B prospects using LangGraph and multiple AI agents.

## 📋 Overview

This project implements an end-to-end outbound lead generation workflow that:
- 🔍 Searches for prospects matching your ICP (Ideal Customer Profile)
- 🎯 Enriches lead data with additional information
- 📊 Scores and ranks leads based on fit
- ✉️ Generates personalized outreach emails
- 📧 Sends emails and tracks responses
- 🔄 Learns from campaign performance and suggests improvements

## 🏗️ Architecture

The system uses **LangGraph** to orchestrate 7 specialized AI agents:

```
ProspectSearch → Enrichment → Scoring → OutreachContent → Send → ResponseTracking → FeedbackTrainer
```

Each agent is modular, configurable via JSON, and communicates through a shared state object.

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.10 or higher
- Git
- API keys (see below)

### 2. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd langgraph-lead-gen

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

Create a `.env` file in the root directory:

```bash
# Required
OPENAI_API_KEY=sk-your-openai-key-here

# Optional (system works with mock data if not provided)
APOLLO_API_KEY=your-apollo-key
CLAY_API_KEY=your-clay-key
CLEARBIT_KEY=your-clearbit-key
SENDGRID_API_KEY=your-sendgrid-key
GOOGLE_SHEET_ID=your-sheet-id
```

### 4. Run the Workflow

```bash
python langgraph_builder.py
```

## 📁 Project Structure

```
langgraph-lead-gen/
├── agents/
│   ├── __init__.py              # Base agent class
│   ├── prospect_search.py       # Searches for leads
│   ├── enrichment.py            # Enriches lead data
│   ├── scoring.py               # Scores and ranks leads
│   ├── outreach_content.py      # Generates emails
│   ├── outreach_executor.py     # Sends emails
│   ├── response_tracker.py      # Tracks responses
│   └── feedback_trainer.py      # Suggests improvements
├── langgraph_builder.py         # Main orchestrator
├── workflow.json                # Workflow configuration
├── .env                         # API keys (create this)
├── .gitignore                   # Git ignore file
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🔧 How It Works

### 1. Workflow Configuration (`workflow.json`)

The entire workflow is defined in a single JSON file. Each step specifies:
- Agent to use
- Input data (can reference previous steps)
- Instructions for the agent
- Tools/APIs needed
- Expected output schema

Example step:
```json
{
  "id": "prospect_search",
  "agent": "ProspectSearchAgent",
  "inputs": {
    "icp": {
      "industry": "SaaS",
      "location": "USA",
      "revenue": { "min": 20000000, "max": 200000000 }
    }
  },
  "instructions": "Search for companies matching ICP",
  "tools": [
    {"name": "ApolloAPI", "config": {"api_key": "{{APOLLO_API_KEY}}"}}
  ]
}
```

### 2. Dynamic Graph Construction

The `langgraph_builder.py` script:
1. Reads `workflow.json`
2. Creates a node for each step
3. Connects nodes in sequence
4. Resolves input references (e.g., `{{prospect_search.output.leads}}`)
5. Executes the graph

### 3. Agent Execution Flow

```mermaid
graph TD
    A[ProspectSearch] -->|leads| B[Enrichment]
    B -->|enriched_leads| C[Scoring]
    C -->|ranked_leads| D[OutreachContent]
    D -->|messages| E[OutreachExecutor]
    E -->|campaign_id| F[ResponseTracker]
    F -->|responses| G[FeedbackTrainer]
    G -->|recommendations| H[Human Approval]
```

## 🎯 Agent Details

### ProspectSearchAgent
- **Purpose**: Find companies matching ICP
- **APIs**: Apollo, Clay
- **Output**: List of leads with contact info

### DataEnrichmentAgent
- **Purpose**: Add additional data to leads
- **APIs**: Hunter.io (free tier: 25 calls/month) OR LLM-based enrichment
- **Output**: Enriched leads with technologies, company size, etc.
- **Unique Feature**: Falls back to intelligent LLM enrichment when APIs aren't available!

### ScoringAgent
- **Purpose**: Score leads based on ICP fit
- **Method**: Weighted scoring algorithm
- **Output**: Ranked list of leads

### OutreachContentAgent
- **Purpose**: Generate personalized emails
- **Method**: LLM-based content generation
- **Output**: Email subject lines and bodies

### OutreachExecutorAgent
- **Purpose**: Send emails
- **APIs**: SendGrid, Apollo
- **Output**: Delivery status for each email

### ResponseTrackerAgent
- **Purpose**: Monitor email engagement
- **APIs**: Apollo, Email tracking
- **Output**: Open rates, reply rates, meetings booked

### FeedbackTrainerAgent
- **Purpose**: Analyze performance and suggest improvements
- **Method**: LLM-based analysis + rule-based heuristics
- **Output**: Actionable recommendations

## 🔑 API Keys Setup

### OpenAI (Required)
1. Go to https://platform.openai.com/
2. Create account and add payment method
3. Navigate to API Keys
4. Create new key
5. Add to `.env` as `OPENAI_API_KEY`

### Apollo.io (Optional)
1. Sign up at https://www.apollo.io/
2. Free tier: 500 credits/month
3. Go to Settings → Integrations → API
4. Copy API key to `.env`

### Clay (Optional)
1. Sign up at https://clay.com/
2. Get API key from Settings
3. Add to `.env`

### SendGrid (Optional)
1. Sign up at https://sendgrid.com/
2. Free tier: 100 emails/day
3. Create API key
4. Add to `.env`

## 🧪 Testing

The system includes mock data fallbacks, so it works even without API keys:

```bash
# Run with mock data (no API keys needed)
python langgraph_builder.py

# Run with real APIs (add keys to .env)
python langgraph_builder.py
```

## 📊 Sample Output

```
==============================================================
LangGraph Prospect-to-Lead Workflow
==============================================================
Loading workflow from workflow.json
Loaded workflow: OutboundLeadGeneration
Number of steps: 7
...
Executing node: prospect_search
Found 3 leads
...
Executing node: scoring
Scored and ranked 3 leads
#1: John Smith at Acme SaaS Inc - Score: 87.50
...
Generated 3 personalized messages
Sent 3/3 emails successfully
...
Tracked 3 responses
Open rate: 66.67%, Reply rate: 33.33%
...
Generated 4 recommendations
==============================================================
```

## 🔄 Extending the Workflow

### Add a New Agent

1. Create new file in `agents/` (e.g., `linkedin_scraper.py`):

```python
from agents import BaseAgent

class LinkedInScraperAgent(BaseAgent):
    def execute(self, inputs):
        # Your logic here
        return {"scraped_data": [...]}
```

2. Add to `langgraph_builder.py`:

```python
self.agent_map = {
    ...
    "LinkedInScraperAgent": LinkedInScraperAgent,
}
```

3. Add step to `workflow.json`:

```json
{
  "id": "linkedin_scrape",
  "agent": "LinkedInScraperAgent",
  "inputs": {"profiles": "{{enrichment.output.linkedin_urls}}"},
  "instructions": "Scrape LinkedIn profiles"
}
```

### Modify Scoring Logic

Edit `agents/scoring.py` → `_calculate_score()` method:

```python
def _calculate_score(self, lead, criteria):
    score = 0.0
    
    # Your custom scoring logic
    if lead.get('company_size') == '500-1000':
        score += 30
    
    if 'VP' in lead.get('role', ''):
        score += 20
    
    return score
```

### Add Conditional Logic

In `langgraph_builder.py`, modify `build_graph()`:

```python
# Add conditional edge
def should_send_email(state):
    score = state['scoring']['output']['ranked_leads'][0]['score']
    return "send" if score > 70 else "skip"

workflow.add_conditional_edges(
    "scoring",
    should_send_email,
    {"send": "send", "skip": END}
)
```

## 🐛 Troubleshooting

### Issue: "Module not found: langgraph"
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "OpenAI API key not found"
```bash
# Check .env file exists and has correct format
cat .env

# Should contain:
OPENAI_API_KEY=sk-...
```

### Issue: "No leads found"
- System will use mock data if APIs fail
- Check API keys are correct
- Verify API rate limits not exceeded

## 📚 Resources

- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [LangChain Docs](https://python.langchain.com/)
- [Apollo API Docs](https://apolloio.github.io/apollo-api-docs/)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)

## 📝 Notes

- The system uses **GPT-4o-mini** by default (cost-effective)
- Email sending is simulated by default (to avoid accidental sends)
- All agents include error handling and fallback to mock data
- Recommendations are saved locally and require human approval

## 🤝 Contributing

Feel free to:
- Add new agents
- Improve scoring algorithms
- Add new data sources
- Enhance email templates

## 📄 License

MIT License - feel free to use for your projects!

---

**Built with ❤️ using LangGraph, LangChain, and OpenAI**