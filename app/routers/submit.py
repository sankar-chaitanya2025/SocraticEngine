from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.engine import get_session
from app.db.repository import attempt_repository
from app.schemas.orchestrator import SubmitRequest, SubmissionResult
from app.services.c_execution import CExecutionService
from app.services.teacher_agent import teacher_agent
from app.services.utility_router import UtilityRouterService
from app.services.generator_agent import generator_agent
from app.services.generator_verification import VerifiedGeneratorService
from app.services.orchestrator import SocraticOrchestrator
from app.core.security import get_current_user
from app.db.models import User

router = APIRouter(prefix="/api/v1")

def get_orchestrator() -> SocraticOrchestrator:
    return SocraticOrchestrator(
        executor=CExecutionService(),
        teacher=teacher_agent,
        router=UtilityRouterService(),
        verified_generator=VerifiedGeneratorService(generator=generator_agent, executor=CExecutionService()),
        repository=attempt_repository,
    )

@router.post("/submit", response_model=SubmissionResult)
async def submit_solution(
    request: SubmitRequest,
    session: AsyncSession = Depends(get_session),
    orchestrator: SocraticOrchestrator = Depends(get_orchestrator),
    current_user: User = Depends(get_current_user),
) -> SubmissionResult:
    try:
        return await orchestrator.handle_submission(
            session=session,
            user_id=current_user.id,
            username=current_user.username,
            topic_tag=request.topic_tag,
            problem_statement=request.problem_statement,
            reference_solution=request.reference_solution,
            student_code=request.student_code,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
