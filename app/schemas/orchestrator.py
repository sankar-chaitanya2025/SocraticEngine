from typing import Optional
from pydantic import BaseModel
from app.schemas.teacher import TeacherEvaluation
from app.schemas.routing import RoutingDecision
from app.schemas.generator import GeneratedProblem
from app.models.execution import ExecutionResult

class SubmitRequest(BaseModel):
    topic_tag: str
    problem_statement: str
    reference_solution: str
    student_code: str

class SubmissionResult(BaseModel):
    evaluation: TeacherEvaluation
    routing: RoutingDecision
    next_problem: Optional[GeneratedProblem] = None
    execution_result: ExecutionResult
    generation_failed: bool = False
