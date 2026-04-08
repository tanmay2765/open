import random
from app.schemas import Observation, Action, Reward
from app.tasks import TASKS
from app.grader import SupportGrader


class SupportEnv:
    def __init__(self):
        self.current_task = None
        self.history = []
        self.done = False
        self.steps = 0
        self.max_steps = 5
        self.grader = SupportGrader()

    # 🔄 Reset environment
    def reset(self):
        self.current_task = random.choice(TASKS)
        self.history = []
        self.done = False
        self.steps = 0

        return self.state()

    # 👀 Current state
    def state(self):
        return Observation(
            ticket_id=self.current_task["id"],
            customer_query=self.current_task["query"],
            conversation_history=self.history,
            status="resolved" if self.done else "open",
            priority=self.current_task["priority"]
        )

    # ⚡ Step function
    def step(self, action: dict):
        if self.done:
            return self.state(), Reward(score=0, reason="Episode already done"), True, {}

        self.steps += 1

        # Validate action using schema
        action_obj = Action(**action)

        # Store message
        message = action_obj.message or ""
        if message:
            self.history.append(message)

        # 🎯 Task-specific score
        task_score = self.grader.grade(self.current_task, message)

        # 🏆 Compute reward
        reward = self.compute_reward(action_obj, task_score)

        # 🛑 Termination logic
        if task_score >= 0.8:
            self.done = True
        elif self.steps >= self.max_steps:
            self.done = True

        # 📊 Extra info
        info = {
            "task_score": task_score,
            "steps": self.steps
        }

        return self.state(), reward, self.done, info

    # 🏆 Reward function
    def compute_reward(self, action: Action, task_score: float):
        # 📈 Reward = task performance
        score = task_score

        # ⏳ Penalize longer conversations
        step_penalty = -0.05 * self.steps

        # ❌ Bad behavior penalty
        penalty = 0.0
        if action.action_type == "close" and task_score < 0.8:
            penalty -= 0.5

        # Combine
        final_score = score + step_penalty + penalty

        # Clamp between -1 and 1
        final_score = max(-1, min(1, final_score))

        return Reward(
            score=final_score,
            reason=(
                f"task_score={task_score}, "
                f"step_penalty={step_penalty}, "
                f"penalty={penalty}"
            )
        )