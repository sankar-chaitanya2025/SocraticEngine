from fastapi import APIRouter
from app.models.execution import ExecutionRequest, ExecutionResult
from app.services.c_execution import c_executor

router = APIRouter(prefix="/api/v1")

@router.post("/execute", response_model=ExecutionResult)
async def execute_code(request: ExecutionRequest):
    return await c_executor.compile_and_run(request.code)
