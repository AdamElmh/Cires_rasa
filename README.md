# Security Agent Chatbot – FastAPI + Rasa NLU

## Features
- Ask about active/inactive agents, patrols, checkpoints, buildings, dashboard, groups, and preferences.
- Flexible natural language understanding via Rasa.

## How to Run

### 1. Start Rasa NLU

```bash
cd rasa
rasa train
rasa run --enable-api --cors "*"
