import re


class SupportGrader:
    """
    Grades agent responses for customer support tasks.
    Uses structural checks + keyword matching to resist keyword-stuffing exploits.
    """

    def grade(self, task: dict, response: str) -> float:
        response = response.lower().strip()

        if not response or len(response) < 10:
            return 0.0

        if task["id"] == "easy_1":
            return self._grade_easy(response)
        elif task["id"] == "medium_1":
            return self._grade_medium(response)
        elif task["id"] == "hard_1":
            return self._grade_hard(response)

        return 0.0

    # ── EASY: Password Reset ──────────────────────────────────
    def _grade_easy(self, response: str) -> float:
        score = 0.0

        # Must mention the resolution method (reset link, new password, etc.)
        reset_patterns = [
            r"reset\s+(your\s+)?password",
            r"password\s+reset",
            r"reset\s+link",
            r"change\s+(your\s+)?password",
            r"new\s+password",
        ]
        if any(re.search(p, response) for p in reset_patterns):
            score += 0.5

        # Must provide actionable steps (go to, click, navigate, visit, etc.)
        action_patterns = [
            r"(go\s+to|click|navigate|visit|open|select)",
            r"(step\s*\d|follow\s+these)",
            r"(settings|account|profile|login\s+page)",
        ]
        if any(re.search(p, response) for p in action_patterns):
            score += 0.3

        # Reasonable length — not just a keyword dump
        word_count = len(response.split())
        if 15 <= word_count <= 300:
            score += 0.2

        return min(score, 1.0)

    # ── MEDIUM: Delayed Order ─────────────────────────────────
    def _grade_medium(self, response: str) -> float:
        score = 0.0

        # Empathy / apology (must be in a sentence, not isolated keyword)
        apology_patterns = [
            r"(i('m|\s+am)\s+sorry|we\s+apologize|apologies\s+for|sorry\s+for\s+(the|your))",
            r"(understand\s+your\s+(frustration|concern|inconvenience))",
        ]
        if any(re.search(p, response) for p in apology_patterns):
            score += 0.3

        # Concrete resolution offered
        resolution_patterns = [
            r"(refund|replacement|reship|expedite|track(ing)?(\s+number)?|new\s+order)",
            r"(ship(ped|ping)?|deliver(y|ed)?|dispatch)",
        ]
        if any(re.search(p, response) for p in resolution_patterns):
            score += 0.35

        # Explains the situation (delay reason or status update)
        explanation_patterns = [
            r"(delay(ed)?|late|behind\s+schedule|longer\s+than\s+expected)",
            r"(status|update|check(ed|ing)?(\s+(on|into))?)",
        ]
        if any(re.search(p, response) for p in explanation_patterns):
            score += 0.15

        # Coherent length
        word_count = len(response.split())
        if 20 <= word_count <= 400:
            score += 0.2

        return min(score, 1.0)

    # ── HARD: Double Charge ───────────────────────────────────
    def _grade_hard(self, response: str) -> float:
        score = 0.0

        # Acknowledges the double charge issue specifically
        ack_patterns = [
            r"(charged?\s+twice|double\s+charge|duplicate\s+(charge|payment|transaction))",
            r"(overcharged|extra\s+charge|billing\s+(error|issue|mistake))",
        ]
        if any(re.search(p, response) for p in ack_patterns):
            score += 0.2

        # Offers investigation / concrete next steps
        investigate_patterns = [
            r"(investigat(e|ing|ion)|look(ing)?\s+into|review(ing)?(\s+your)?)",
            r"(check(ing|ed)?\s+(your|the|our)\s+(records?|account|system|transaction))",
        ]
        if any(re.search(p, response) for p in investigate_patterns):
            score += 0.2

        # Offers refund as resolution
        refund_patterns = [
            r"(refund|reimburse|credit\s+back|reverse\s+the\s+charge|money\s+back)",
        ]
        if any(re.search(p, response) for p in refund_patterns):
            score += 0.15

        # Empathy
        empathy_patterns = [
            r"(sorry|apologize|apologies|understand\s+your)",
        ]
        if any(re.search(p, response) for p in empathy_patterns):
            score += 0.1

        # Coherent length — hard task demands thorough response
        word_count = len(response.split())
        if 25 <= word_count <= 500:
            score += 0.35

        return min(score, 1.0)