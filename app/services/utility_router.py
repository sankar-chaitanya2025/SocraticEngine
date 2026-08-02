import math
from app.schemas.routing import TopicMastery, RoutingDecision, DifficultyZone

def compute_utility(s_q: float, mu: float = 0.5, sigma: float = 0.2) -> float:
    """U(q'|pi_S) = exp(-(s_q - mu)^2 / (2*sigma^2)) — Socratic-Zero Eq. 6."""
    s_q = max(0.0, min(1.0, s_q))  # clamp before use
    return math.exp(-((s_q - mu) ** 2) / (2 * sigma ** 2))

def classify_zone(s_q: float, attempt_count: int, min_attempts: int = 3) -> DifficultyZone:
    if attempt_count < min_attempts:
        return DifficultyZone.LEARNING
    if s_q == 1.0:
        return DifficultyZone.MASTERED
    if s_q == 0.0:
        return DifficultyZone.TOO_DIFFICULT
    return DifficultyZone.LEARNING

class UtilityRouterService:
    async def route_next_problem(self, mastery: TopicMastery, k: int = 8) -> RoutingDecision:
        s_q = mastery.rolling_success_rate(k)
        attempt_count = len(mastery.attempts)
        zone = classify_zone(s_q, attempt_count)
        utility = compute_utility(s_q)
        bypass_generation = (zone == DifficultyZone.TOO_DIFFICULT)
        
        target_difficulty_hint = ""
        if zone == DifficultyZone.MASTERED:
            target_difficulty_hint = "harder_variant"
        elif zone == DifficultyZone.LEARNING:
            target_difficulty_hint = "targeted_remediation"
        elif zone == DifficultyZone.TOO_DIFFICULT:
            target_difficulty_hint = "remedial_bypass"
            
        return RoutingDecision(
            topic_tag=mastery.topic_tag,
            success_rate=s_q,
            zone=zone,
            utility_score=utility,
            bypass_generation=bypass_generation,
            target_difficulty_hint=target_difficulty_hint
        )
