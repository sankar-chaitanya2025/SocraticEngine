from pydantic import BaseModel
from datetime import datetime
from enum import Enum
from typing import List

class TopicAttempt(BaseModel):
    correct: bool
    timestamp: datetime

class DifficultyZone(str, Enum):
    MASTERED = "mastered"
    LEARNING = "learning"
    TOO_DIFFICULT = "too_difficult"

class TopicMastery(BaseModel):
    topic_tag: str
    attempts: List[TopicAttempt] = []

    def rolling_success_rate(self, k: int = 8) -> float:
        if not self.attempts:
            return 0.0
        # Get the last k attempts (or all if fewer than k)
        recent = self.attempts[-k:]
        correct_count = sum(1 for attempt in recent if attempt.correct)
        return float(correct_count) / len(recent)

class RoutingDecision(BaseModel):
    topic_tag: str
    success_rate: float
    zone: DifficultyZone
    utility_score: float
    bypass_generation: bool
    target_difficulty_hint: str
