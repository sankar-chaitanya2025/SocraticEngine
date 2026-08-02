import pytest
import math
from datetime import datetime
from app.schemas.routing import TopicMastery, TopicAttempt, DifficultyZone
from app.services.utility_router import compute_utility, classify_zone, UtilityRouterService

def test_compute_utility():
    # s_q = 0.5 gives max utility (~1.0)
    assert math.isclose(compute_utility(0.5), 1.0, rel_tol=1e-5)
    
    # s_q = 0.0 and s_q = 1.0 give equal, much lower utility (Gaussian symmetry)
    u_0 = compute_utility(0.0)
    u_1 = compute_utility(1.0)
    assert math.isclose(u_0, u_1, rel_tol=1e-5)
    assert u_0 < 1.0
    
    # Clamping behavior
    assert compute_utility(-0.5) == compute_utility(0.0)
    assert compute_utility(1.5) == compute_utility(1.0)

def test_classify_zone():
    # Cold-start behavior with fewer than min_attempts recorded
    assert classify_zone(1.0, attempt_count=2, min_attempts=3) == DifficultyZone.LEARNING
    assert classify_zone(0.0, attempt_count=0, min_attempts=3) == DifficultyZone.LEARNING
    
    # zone boundaries at s_q = 0, s_q = 1, and mid-range values
    assert classify_zone(1.0, attempt_count=3, min_attempts=3) == DifficultyZone.MASTERED
    assert classify_zone(0.0, attempt_count=3, min_attempts=3) == DifficultyZone.TOO_DIFFICULT
    assert classify_zone(0.5, attempt_count=3, min_attempts=3) == DifficultyZone.LEARNING
    assert classify_zone(0.99, attempt_count=10, min_attempts=3) == DifficultyZone.LEARNING

@pytest.mark.asyncio
async def test_utility_router_service():
    service = UtilityRouterService()
    
    # Create a mastery with 4 attempts, all correct (s_q = 1.0)
    now = datetime.now()
    attempts = [TopicAttempt(correct=True, timestamp=now) for _ in range(4)]
    mastery = TopicMastery(topic_tag="pointers", attempts=attempts)
    
    decision = await service.route_next_problem(mastery)
    
    assert decision.topic_tag == "pointers"
    assert decision.success_rate == 1.0
    assert decision.zone == DifficultyZone.MASTERED
    assert decision.bypass_generation is False
    assert decision.target_difficulty_hint == "harder_variant"

@pytest.mark.asyncio
async def test_utility_router_service_too_difficult():
    service = UtilityRouterService()
    
    # Create a mastery with 3 attempts, all incorrect (s_q = 0.0)
    now = datetime.now()
    attempts = [TopicAttempt(correct=False, timestamp=now) for _ in range(3)]
    mastery = TopicMastery(topic_tag="recursion", attempts=attempts)
    
    decision = await service.route_next_problem(mastery)
    
    assert decision.success_rate == 0.0
    assert decision.zone == DifficultyZone.TOO_DIFFICULT
    assert decision.bypass_generation is True
    assert decision.target_difficulty_hint == "remedial_bypass"
