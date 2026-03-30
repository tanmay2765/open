from fastapi import FastAPI
from app.env import SupportEnv

app = FastAPI(title="OpenEnv Support System")

env = SupportEnv()


@app.get("/")
def home():
    return {
        "status": "running",
        "message": "OpenEnv Customer Support Environment"
    }


@app.post("/reset")
def reset():
    return env.reset()


@app.post("/step")
def step(action: dict):
    return env.step(action)