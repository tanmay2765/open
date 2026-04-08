import os
import json
from openai import OpenAI
from app.env import SupportEnv
from app.tasks import TASKS

# ==============================
# REQUIRED ENV VARIABLES
# ==============================
API_BASE_URL = os.getenv("API_BASE_URL") or "https://openrouter.ai/api/v1"
API_KEY = os.getenv("HF_TOKEN")
MODEL_NAME = os.getenv("MODEL_NAME") or "nvidia/nemotron-3-super-120b-a12b:free"

# ==============================
# CLIENT SETUP
# ==============================
client = OpenAI(
    base_url=API_BASE_URL,
    api_key=API_KEY,
)

# ==============================
# CONFIG
# ==============================
MAX_STEPS = 5
TEMPERATURE = 0.0

SYSTEM_PROMPT = """
You are a highly skilled customer support agent.

Rules:
- Always be polite and empathetic
- If the customer is unhappy, apologize
- ALWAYS provide a clear resolution (refund/replacement/steps)
- Then optionally ask for additional details
- Be concise but helpful
- Avoid vague answers
"""

# ==============================
# GENERATE RESPONSE
# ==============================
def generate_response(query, history):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": query},
    ]

    # Add conversation history (for learning context)
    for msg in history:
        messages.append({"role": "assistant", "content": msg})

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=TEMPERATURE,
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        print("⚠️ LLM Error:", e)
        return f"""
Sorry for the inconvenience.

We understand your issue: {query}

We will investigate this and resolve it, including refund if applicable.
"""


# ==============================
# RUN ONE TASK (EPISODE)
# ==============================
def run_episode(env, task):
    # Force a specific task for deterministic evaluation
    env.current_task = task
    env.history = []
    env.done = False
    env.steps = 0
    state = env.state()

    best_task_score = 0.0
    done = False
    steps = 0

    print(f"[START] Task: {task['id']} | Query: {task['query']}")

    while not done and steps < MAX_STEPS:
        message = generate_response(
            state.customer_query,
            state.conversation_history
        )

        action = {
            "action_type": "reply",
            "message": message
        }

        state, reward, done, info = env.step(action)
        task_score = info.get("task_score", 0)
        best_task_score = max(best_task_score, task_score)

        print(f"[STEP] step={steps+1} | action={json.dumps(action)} | reward={round(reward.score, 3)} | task_score={round(task_score, 3)} | done={done}")

        steps += 1

    print(f"[END] Task: {task['id']} | Best Task Score: {round(best_task_score, 3)} | Steps: {steps}")
    return best_task_score


# ==============================
# MAIN BENCHMARK
# ==============================
def main():
    env = SupportEnv()
    scores = []

    for i, task in enumerate(TASKS):
        print(f"\n{'='*50}")
        print(f"Episode {i+1}/{len(TASKS)}")
        print(f"{'='*50}")
        score = run_episode(env, task)
        scores.append({"task_id": task["id"], "score": round(score, 3)})

    print(f"\n{'='*50}")
    print("FINAL RESULTS")
    print(f"{'='*50}")

    for result in scores:
        print(f"  {result['task_id']}: {result['score']}")

    avg = sum(r["score"] for r in scores) / len(scores)
    print(f"\n  Average Score: {round(avg, 3)}")


if __name__ == "__main__":
    main()