from pydantic import BaseModel, Field, validator
from typing import List, Optional


# 👀 What the agent sees
class Observation(BaseModel):
    ticket_id: str = Field(..., description="Unique ticket identifier")
    customer_query: str = Field(..., description="Customer's issue")
    conversation_history: List[str] = Field(default_factory=list)
    status: str = Field(..., description="Ticket status: open/resolved")
    priority: str = Field(..., description="Priority: low/medium/high")

    @validator("status")
    def validate_status(cls, v):
        allowed = ["open", "pending", "resolved"]
        if v not in allowed:
            raise ValueError(f"status must be one of {allowed}")
        return v

    @validator("priority")
    def validate_priority(cls, v):
        allowed = ["low", "medium", "high"]
        if v not in allowed:
            raise ValueError(f"priority must be one of {allowed}")
        return v


# 🎮 What the agent does
class Action(BaseModel):
    action_type: str = Field(..., description="Action type: reply/escalate/close")
    message: Optional[str] = Field(None, description="Response message")

    @validator("action_type")
    def validate_action_type(cls, v):
        allowed = ["reply", "escalate", "close"]
        if v not in allowed:
            raise ValueError(f"action_type must be one of {allowed}")
        return v


# 🏆 Feedback to the agent
class Reward(BaseModel):
    score: float = Field(..., description="Reward score between -1 and 1")
    reason: str = Field(..., description="Explanation of reward")

    @validator("score")
    def validate_score(cls, v):
        if v < -1 or v > 1:
            raise ValueError("score must be between -1 and 1")
        return v