import pytest
from typing import Optional
from app.schemas.generator import GeneratedProblem
from app.schemas.routing import DifficultyZone
from app.services.generator_verification import VerifiedGeneratorService, MaxRetriesExceededError
from app.services.c_execution import CExecutionService

class MockGeneratorAgent:
    def __init__(self):
        self.call_count = 0
        self.last_extra_context = None

    async def generate(self, topic_tag: str, zone: DifficultyZone, utility_score: float,
                       error_category: Optional[str], last_student_code: Optional[str] = None,
                       extra_context: Optional[str] = None) -> GeneratedProblem:
        self.call_count += 1
        self.last_extra_context = extra_context
        
        if self.call_count == 1:
            return GeneratedProblem(
                problem_type="code",
                topic_tag=topic_tag,
                difficulty_hint="targeted_remediation",
                utility_score=utility_score,
                question="Write a program to print 42.",
                optimal_solution="""#include <stdio.h>\nint main() { printf("42") return 0; }""",
                test_cases=[{"stdin": "", "expected_stdout": "42"}]
            )
        else:
            return GeneratedProblem(
                problem_type="code",
                topic_tag=topic_tag,
                difficulty_hint="targeted_remediation",
                utility_score=utility_score,
                question="Write a program to print 42.",
                optimal_solution="""#include <stdio.h>\nint main() { printf("42"); return 0; }""",
                test_cases=[{"stdin": "", "expected_stdout": "42"}]
            )

@pytest.mark.asyncio
async def test_generator_verification_flow():
    mock_generator = MockGeneratorAgent()
    executor = CExecutionService() 
    service = VerifiedGeneratorService(generator=mock_generator, executor=executor) # type: ignore
    
    problem = await service.generate_and_verify(
        topic_tag="syntax",
        zone=DifficultyZone.LEARNING,
        utility_score=0.8,
        error_category="Syntax"
    )
    
    assert mock_generator.call_count == 2
    assert "printf(\"42\");" in problem.optimal_solution # type: ignore
    
    assert mock_generator.last_extra_context is not None
    assert "error:" in mock_generator.last_extra_context.lower()
