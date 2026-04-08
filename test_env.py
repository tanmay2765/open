from app.env import SupportEnv

env = SupportEnv()

state = env.reset()
print("\nInitial State:\n", state)

done = False

while not done:
    action = {
    "action_type": "reply",
    "message": "Sorry for the issue. We will investigate the double charge and process a refund."
    }
    state, reward, done, _ = env.step(action)

    print("\nNew State:\n", state)
    print("Reward:", reward)
    print("Done:", done)