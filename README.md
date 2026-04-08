---
title: OpenENV RL Project
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# OpenEnv Customer Support Environment

## 🚀 Overview
This project implements a real-world OpenEnv-compliant environment simulating customer support tasks. It allows AI agents to interact with support tickets via a standard `step`/`reset`/`state` API and receive structured rewards based on response quality, empathy, and resolution accuracy.

## 🎯 Features
- Real-world task simulation (customer support ticket resolution)
- Full OpenEnv API compliance (`step`, `reset`, `state`)
- Typed Observation, Action, Reward schemas (Pydantic)
- Multi-task evaluation with clear difficulty progression (easy → medium → hard)
- Dense reward function with partial progress signals and bad-behavior penalties
- Session-based API for concurrent episode isolation
- LLM-based baseline agent with deterministic evaluation

## 🧠 Environment Design

### Observation Space
| Field                  | Type       | Description                          |
|------------------------|------------|--------------------------------------|
| `ticket_id`            | `string`   | Unique ticket identifier             |
| `customer_query`       | `string`   | The customer's issue/question        |
| `conversation_history` | `list[str]`| All prior agent responses            |
| `status`               | `string`   | Ticket status: `open` / `resolved`   |
| `priority`             | `string`   | Priority level: `low`/`medium`/`high`|

### Action Space
| Field         | Type     | Description                              |
|---------------|----------|------------------------------------------|
| `action_type` | `string` | One of: `reply`, `escalate`, `close`     |
| `message`     | `string` | The agent's response message (optional)  |

### Reward
- **Range:** `-1.0` to `1.0`
- **Components:**
  - `task_score`: Grader score based on response quality (0.0–1.0)
  - `step_penalty`: `-0.05 × step_number` (penalizes inefficiency)
  - `close_penalty`: `-0.5` if agent closes an unresolved ticket (task_score < 0.8)
- **Formula:** `reward = clamp(task_score + step_penalty + close_penalty, -1, 1)`

## 🧪 Tasks

| Task ID    | Difficulty | Query                                   | Priority | Grading Focus                          |
|------------|------------|-----------------------------------------|----------|----------------------------------------|
| `easy_1`   | Easy       | "How do I reset my password?"           | Low      | Provides clear reset instructions      |
| `medium_1` | Medium     | "My order is delayed and I am very angry!" | Medium | Empathy + concrete resolution offer    |
| `hard_1`   | Hard       | "I was charged twice. What is going on?"| High     | Acknowledges issue + investigates + offers refund |

### Difficulty Progression
- **Easy:** Single keyword-phrase match (password reset instructions) → straightforward
- **Medium:** Requires empathy + resolution + explanation → multi-criteria
- **Hard:** Requires issue acknowledgment + investigation + refund + empathy → highest bar

## 📊 Baseline Scores

Baseline results using `nvidia/nemotron-3-super-120b-a12b:free` via OpenRouter at `temperature=0.0`:

| Task       | Best Task Score | Steps |
|------------|-----------------|-------|
| `easy_1`   | 1.0             | 1     |
| `medium_1` | 1.0             | 1     |
| `hard_1`   | 1.0             | 1     |
| **Average**| **1.0**         | **1** |

> All tasks resolved in a single step. Scores are deterministic at temperature=0.0. Run `python inference.py` to reproduce.

## ▶️ Setup & Run

### Prerequisites
- Python 3.11+
- An OpenAI-compatible API key (OpenRouter, HuggingFace, etc.)

### Local Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export HF_TOKEN="your-api-key-here"
export API_BASE_URL="https://openrouter.ai/api/v1"       # optional
export MODEL_NAME="nvidia/nemotron-3-super-120b-a12b:free" # optional

# Start the API server
uvicorn app.api:app --host 0.0.0.0 --port 7860

# Run the baseline inference (in another terminal)
python inference.py
```

### Docker
```bash
docker build -t openenv-support .
docker run -p 7860:7860 -e HF_TOKEN="your-key" openenv-support
```

### API Endpoints

| Method | Endpoint  | Description                      |
|--------|-----------|----------------------------------|
| GET    | `/`       | Health check                     |
| POST   | `/reset`  | Reset env, returns `session_id`  |
| POST   | `/step`   | Submit action, requires `session_id` |
| GET    | `/state`  | Get current state for a session  |

## 📁 Project Structure
```
├── app/
│   ├── api.py        # FastAPI endpoints (session-based)
│   ├── env.py        # SupportEnv class (step/reset/state)
│   ├── grader.py     # Task-specific grading logic
│   ├── schemas.py    # Pydantic models (Observation, Action, Reward)
│   └── tasks.py      # Task definitions (easy/medium/hard)
├── inference.py      # Baseline LLM agent script
├── openenv.yaml      # OpenEnv specification file
├── Dockerfile        # Container configuration
├── requirements.txt  # Python dependencies
└── README.md
```

## 📝 License
MIT