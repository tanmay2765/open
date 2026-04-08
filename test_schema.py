from app.schemas import Observation, Action, Reward

# Test Observation
obs = Observation(
    ticket_id="1",
    customer_query="My order is late",
    conversation_history=[],
    status="open",
    priority="high"
)

print(obs)

# Test Action
action = Action(
    action_type="reply",
    message="Sorry for the delay!"
)

print(action)

# Test Reward
reward = Reward(
    score=0.8,
    reason="Good response"
)

print(reward)