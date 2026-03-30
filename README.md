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
This project implements a real-world OpenEnv-compliant environment simulating customer support tasks. It allows AI agents to interact with tasks via a standard step/reset/state API and receive structured rewards.

## 🎯 Features
- Real-world task simulation (customer support)
- OpenEnv API compliance
- Multi-task evaluation (easy, medium, hard)
- Dynamic reward function
- LLM-based agent support

## 🧠 Environment Design

### Observation
- ticket_id
- customer_query
- conversation_history
- status
- priority

### Action
- action_type (reply/close)
- message

### Reward
- Score between -1 and 1
- Based on correctness, efficiency, and behavior

## 🧪 Tasks
- Easy: Password reset
- Medium: Delayed order
- Hard: Double charge issue

## ▶️ Run Locally

```bash
pip install -r requirements.txt
uvicorn app.api:app --reload