import json
import httpx
import logging
from typing import Optional, Dict, Any
from app.models.ollama import OllamaResponse
from app.core.config import settings

logger = logging.getLogger(__name__)

class OllamaService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.max_retries = 3
        self.client = httpx.AsyncClient(timeout=settings.OLLAMA_TIMEOUT)

    def _sanitize_json(self, raw_text: str) -> str:
        text = raw_text.strip()
        if text.startswith("```json"):
            text = text[len("```json"):]
        elif text.startswith("```"):
            text = text[len("```"):]
        if text.endswith("```"):
            text = text[:-len("```")]
        
        text = text.strip()
        
        first_brace = text.find("{")
        last_brace = text.rfind("}")
        first_bracket = text.find("[")
        last_bracket = text.rfind("]")
        
        if first_brace != -1 and last_brace != -1:
            if first_bracket == -1 or first_brace < first_bracket:
                return text[first_brace : last_brace + 1]
        
        if first_bracket != -1 and last_bracket != -1:
            return text[first_bracket : last_bracket + 1]
            
        return text

    def _validate_against_schema(self, data: dict, schema: dict) -> bool:
        if not isinstance(data, dict):
            return False
        for key in schema.keys():
            if key not in data:
                return False
        return True

    async def generate(self, model: str, prompt: str, system: Optional[str] = None, response_schema: Optional[Dict[str, Any]] = None) -> OllamaResponse:
        current_prompt = prompt
        
        for attempt in range(self.max_retries):
            payload = {
                "model": model,
                "prompt": current_prompt,
                "stream": False
            }
            if system:
                payload["system"] = system
                
            if response_schema:
                payload["format"] = "json"
                if attempt == 0:
                    payload["prompt"] = f"{current_prompt}\n\nPlease respond strictly in JSON format matching this structure: {json.dumps(response_schema)}"
                
            try:
                response = await self.client.post(f"{self.base_url}/api/generate", json=payload)
                response.raise_for_status()
                data = response.json()
                
                raw_content = data.get("response", "")
                
                if response_schema:
                    sanitized_content = self._sanitize_json(raw_content)
                    try:
                        parsed_json = json.loads(sanitized_content)
                        if self._validate_against_schema(parsed_json, response_schema):
                            return OllamaResponse(
                                success=True,
                                content=sanitized_content,
                                model=model,
                                retries=attempt,
                                error=None
                            )
                        else:
                            current_prompt = f"{prompt}\n\nYour previous response was missing required keys. Please respond strictly with valid JSON matching: {json.dumps(response_schema)}"
                    except json.JSONDecodeError:
                        current_prompt = f"{prompt}\n\nYour previous response was not valid JSON. Please respond strictly with valid JSON matching: {json.dumps(response_schema)}"
                else:
                    return OllamaResponse(
                        success=True,
                        content=raw_content,
                        model=model,
                        retries=attempt,
                        error=None
                    )
                    
            except httpx.ConnectError:
                return OllamaResponse(
                    success=False,
                    content="",
                    model=model,
                    retries=attempt,
                    error=f"Ollama is not running at {self.base_url}."
                )
            except httpx.TimeoutException:
                return OllamaResponse(
                    success=False,
                    content="",
                    model=model,
                    retries=attempt,
                    error="Ollama timed out while generating the response."
                )
            except Exception as e:
                return OllamaResponse(
                    success=False,
                    content="",
                    model=model,
                    retries=attempt,
                    error=str(e)
                )

        return OllamaResponse(
            success=False,
            content="",
            model=model,
            retries=self.max_retries,
            error="Failed to get a valid response after maximum retries."
        )

ollama_service = OllamaService()
