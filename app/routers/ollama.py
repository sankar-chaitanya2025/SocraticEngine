from fastapi import APIRouter
from app.models.ollama import OllamaRequest, OllamaResponse
from app.services.ollama import ollama_service

router = APIRouter(prefix="/api/v1")

@router.post("/generate", response_model=OllamaResponse)
async def generate_response(request: OllamaRequest):
    return await ollama_service.generate(
        model=request.model,
        prompt=request.prompt,
        system=request.system,
        response_schema=request.response_schema
    )
