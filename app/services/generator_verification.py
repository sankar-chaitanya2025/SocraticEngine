import logging
from typing import Optional
from pydantic import BaseModel
from app.schemas.generator import GeneratedProblem
from app.services.generator_agent import GeneratorAgent
from app.services.c_execution import CExecutionService
from app.schemas.routing import DifficultyZone
from app.models.execution import ExecutionResult

logger = logging.getLogger(__name__)

class MaxRetriesExceededError(Exception):
    pass

class GenerationAttemptLog(BaseModel):
    attempt_number: int
    compiler_stderr: Optional[str] = None
    execution_passed: bool
    failure_reason: Optional[str] = None

class VerifiedGeneratorService:
    def __init__(self, generator: GeneratorAgent, executor: CExecutionService):
        self.generator = generator
        self.executor = executor
        self.MAX_RETRIES = 3

    async def generate_and_verify(self, topic_tag: str, zone: DifficultyZone, utility_score: float, 
                                  error_category: Optional[str], last_student_code: Optional[str] = None) -> GeneratedProblem:
        attempt_logs: list[GenerationAttemptLog] = []
        compiler_feedback: Optional[str] = None

        for attempt in range(1, self.MAX_RETRIES + 1):
            problem = await self.generator.generate(
                topic_tag, zone, utility_score, error_category, last_student_code,
                extra_context=compiler_feedback,
            )

            if problem.problem_type == "mcq":
                if problem.options:
                    correct_opts = sum(1 for opt in problem.options if opt.is_correct)
                    if correct_opts != 1:
                        compiler_feedback = f"MCQ must have exactly 1 correct option, but found {correct_opts}."
                        attempt_logs.append(GenerationAttemptLog(
                            attempt_number=attempt, execution_passed=False,
                            failure_reason="mcq_validation_error"
                        ))
                        continue
                return problem

            if not problem.optimal_solution:
                compiler_feedback = "optimal_solution cannot be empty for code problems."
                attempt_logs.append(GenerationAttemptLog(
                    attempt_number=attempt, execution_passed=False, failure_reason="missing_solution"))
                continue

            test_cases = problem.test_cases or []
            first_stdin = test_cases[0].get("stdin", "") if test_cases else ""
            
            result = await self.executor.compile_and_run(
                c_code=problem.optimal_solution,
                stdin=first_stdin
            )

            if result.exit_code != 0 and "error:" in (result.stderr or "").lower():
                compiler_feedback = result.stderr
                attempt_logs.append(GenerationAttemptLog(
                    attempt_number=attempt, compiler_stderr=result.stderr,
                    execution_passed=False, failure_reason="compile_error"))
                continue
                
            if test_cases:
                all_tests_pass = await self._run_all_test_cases(problem, first_result=result)
                if not all_tests_pass:
                    compiler_feedback = ("Compiled, but optimal_solution output did not match "
                                          "expected_stdout for one or more test_cases.")
                    attempt_logs.append(GenerationAttemptLog(
                        attempt_number=attempt, execution_passed=False,
                        failure_reason="test_mismatch"))
                    continue

            attempt_logs.append(GenerationAttemptLog(attempt_number=attempt, execution_passed=True))
            return problem

        logger.error(f"Generator failed self-verification after {self.MAX_RETRIES} attempts "
                     f"for topic={topic_tag}", extra={"attempt_logs": [log.model_dump() for log in attempt_logs]})
        raise MaxRetriesExceededError(
            f"Could not produce a verified problem for {topic_tag} after {self.MAX_RETRIES} attempts")

    async def _run_all_test_cases(self, problem: GeneratedProblem, first_result: ExecutionResult) -> bool:
        test_cases = problem.test_cases or []
        for i, tc in enumerate(test_cases):
            expected = tc.get("expected_stdout", "").strip()
            if i == 0:
                out = first_result.stdout.strip()
                if out != expected:
                    return False
                continue
            
            res = await self.executor.compile_and_run(c_code=problem.optimal_solution, stdin=tc.get("stdin", "")) # type: ignore
            if res.exit_code != 0 or res.stdout.strip() != expected:
                return False
        return True
