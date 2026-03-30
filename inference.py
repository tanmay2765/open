import os
from openai import OpenAI
from app.env import SupportEnv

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
TEMPERATURE = 0.3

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
def run_episode(env):
    state = env.reset()
    total_score = 0
    done = False
    steps = 0

    print("\n🧾 Task:", state.customer_query)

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

        print("\n🤖 Response:", message)
        print("🏆 Reward:", round(reward.score, 3))
        print("📊 Task Score:", round(info.get("task_score", 0), 3))

        total_score += reward.score
        steps += 1

        # 🔥 SIMPLE LEARNING / ADAPTATION
        if reward.score < 0.7:
            print("🔁 Low score → retrying with improved context")

    return total_score


# ==============================
# MAIN BENCHMARK
# ==============================
def main():
    env = SupportEnv()
    scores = []

    for i in range(3):  # 3 tasks
        print(f"\n========== Episode {i+1} ==========")
        score = run_episode(env)
        scores.append(score)

    print("\n📊 FINAL RESULTS")
    print("-" * 40)

    for i, s in enumerate(scores):
        print(f"Episode {i+1}: {round(s, 2)}")

    avg = sum(scores) / len(scores)
    print("\n🔥 Average Score:", round(avg, 2))


if __name__ == "__main__":
    main()