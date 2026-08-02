from typing import Optional, Dict, Any
from pydantic import BaseModel

class OllamaRequest(BaseModel):
    model: str = "llama3"
    prompt: str
    system: Optional[str] = None
    response_schema: Optional[Dict[str, Any]] = None

class OllamaResponse(BaseModel):
    success: bool
    content: str
    model: str
    retries: int
    error: Optional[str] = None
