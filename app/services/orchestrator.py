import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.c_execution import CExecutionService
from app.services.teacher_agent import TeacherAgent
from app.services.utility_router import UtilityRouterService
from app.services.generator_verification import VerifiedGeneratorService, MaxRetriesExceededError
from app.services.problem_bank import get_remedial_problem
from app.db.repository import AttemptRepository
from app.schemas.orchestrator import SubmissionResult

logger = logging.getLogger(__name__)

class SocraticOrchestrator:
    def __init__(
        self,
        executor: CExecutionService,
        teacher: TeacherAgent,
        router: UtilityRouterService,
        verified_generator: VerifiedGeneratorService,
        repository: AttemptRepository,
    ):
        self.executor = executor
        self.teacher = teacher
        self.router = router
        self.verified_generator = verified_generator
        self.repository = repository

    async def handle_submission(
        self,
        session: AsyncSession,
        user_id: int,
        username: str,
        topic_tag: str,
        problem_statement: str,
        reference_solution: str,
        student_code: str,
    ) -> SubmissionResult:
        # Step 1: Run student code in sandbox
        exec_result = await self.executor.compile_and_run(c_code=student_code)

        # Step 2: Teacher evaluates — deterministic pre-check + LLM Socratic feedback
        evaluation = await self.teacher.evaluate(
            problem_statement=problem_statement,
            student_code=student_code,
            reference_solution=reference_solution,
            result=exec_result,
        )

        # Step 3: Persist attempt to DB
        tag = await self.repository.get_or_create_tag(session, topic_tag)
        await self.repository.record_attempt(
            session=session,
            user_id=user_id,
            tag_id=tag.id,
            correct=evaluation.is_correct,
            error_category=evaluation.error_category if not evaluation.is_correct else None,
            submitted_code=student_code,
        )
        await session.commit()

        # Step 4: Query recent attempts and build TopicMastery
        mastery = await self.repository.get_recent_attempts(session, user_id, topic_tag)

        # Step 5: Compute utility and routing decision
        routing = await self.router.route_next_problem(mastery)

        # Step 6: Generate next problem (or bypass for too-difficult zone)
        next_problem = None
        generation_failed = False

        if routing.bypass_generation:
            logger.info(f"Bypassing generation for user={username}, topic={topic_tag} (TOO_DIFFICULT zone)")
            next_problem = get_remedial_problem(topic_tag)
        else:
            try:
                next_problem = await self.verified_generator.generate_and_verify(
                    topic_tag=topic_tag,
                    zone=routing.zone,
                    utility_score=routing.utility_score,
                    error_category=evaluation.error_category if not evaluation.is_correct else None,
                    last_student_code=student_code if not evaluation.is_correct else None,
                )
            except MaxRetriesExceededError:
                logger.error(f"Generator exhausted retries for user={username}, topic={topic_tag}")
                generation_failed = True
                next_problem = get_remedial_problem(topic_tag)

        return SubmissionResult(
            evaluation=evaluation,
            routing=routing,
            next_problem=next_problem,
            execution_result=exec_result,
            generation_failed=generation_failed,
        )
