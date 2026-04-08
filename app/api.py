import uuid
from fastapi import FastAPI, HTTPException
from app.env import SupportEnv
from app.schemas import Action

app = FastAPI(title="OpenEnv Support System")

# Session-based environment store to prevent global state conflicts
active_sessions: dict[str, SupportEnv] = {}


@app.get("/")
def home():
    return {
        "status": "running",
        "message": "OpenEnv Customer Support Environment"
    }


@app.post("/reset")
def reset(session_id: str = None):
    """Reset environment. Creates a new session if none provided."""
    if not session_id:
        session_id = str(uuid.uuid4())

    env = SupportEnv()
    active_sessions[session_id] = env
    obs = env.reset()

    return {
        "session_id": session_id,
        "observation": obs.dict()
    }


@app.post("/step")
def step(action: Action, session_id: str = None):
    """Take a step in the environment. Requires a valid session_id from /reset."""
    if not session_id or session_id not in active_sessions:
        raise HTTPException(
            status_code=400,
            detail="Invalid or missing session_id. Call /reset first."
        )

    env = active_sessions[session_id]
    state, reward, done, info = env.step(action.dict())

    # Clean up finished sessions
    if done:
        del active_sessions[session_id]

    return {
        "session_id": session_id,
        "observation": state.dict(),
        "reward": reward.dict(),
        "done": done,
        "info": info
    }


@app.get("/state")
def get_state(session_id: str):
    """Get current state for a session."""
    if session_id not in active_sessions:
        raise HTTPException(
            status_code=400,
            detail="Invalid session_id."
        )

    env = active_sessions[session_id]
    return {
        "session_id": session_id,
        "observation": env.state().dict()
    }