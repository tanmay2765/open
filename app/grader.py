class SupportGrader:
    def grade(self, task, response: str) -> float:
        response = response.lower()

        # 🟢 EASY TASK
        if task["id"] == "easy_1":
            if "reset" in response or "password" in response:
                return 1.0
            return 0.0

        # 🟡 MEDIUM TASK
        elif task["id"] == "medium_1":
            score = 0.0

            if "sorry" in response:
                score += 0.4

            if "refund" in response or "delay" in response or "replace" in response:
                score += 0.4

            if len(response) > 20:
                score += 0.2

            return min(score, 1.0)

        # 🔴 HARD TASK
        elif task["id"] == "hard_1":
            score = 0.0

            if "refund" in response or "charged twice" in response:
                score += 0.5

            if "investigate" in response or "check" in response:
                score += 0.3

            if "sorry" in response:
                score += 0.2

            return min(score, 1.0)

        return 0.0