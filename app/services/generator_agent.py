import json
import logging
from typing import Optional, Literal
from app.services.ollama import OllamaService, ollama_service
from app.schemas.generator import GeneratedProblem
from app.schemas.routing import DifficultyZone
from app.core.config import settings

logger = logging.getLogger(__name__)

def choose_problem_type(error_category: Optional[str], zone: DifficultyZone) -> Literal["mcq", "code"]:
    if error_category == "Syntax":
        return "mcq"
    if error_category in ("Logic", "Memory", "Complexity"):
        return "code"
    if zone == DifficultyZone.MASTERED:
        return "code"
    return "code"

class GeneratorAgent:
    def __init__(self, ollama: OllamaService):
        self.ollama = ollama

    async def generate(self, topic_tag: str, zone: DifficultyZone, utility_score: float,
                       error_category: Optional[str], last_student_code: Optional[str] = None,
                       extra_context: Optional[str] = None) -> GeneratedProblem:
                       
        problem_type = choose_problem_type(error_category, zone)
        
        difficulty_hint_map = {
            DifficultyZone.MASTERED: "harder_variant",
            DifficultyZone.LEARNING: "targeted_remediation",
            DifficultyZone.TOO_DIFFICULT: "remedial_bypass"
        }
        # Cast safely for Pydantic Literal
        difficulty_hint: Literal["harder_variant", "targeted_remediation", "remedial_bypass"] = difficulty_hint_map.get(
            zone, "targeted_remediation" # type: ignore
        ) 
        
        system_prompt = "You are a C/DSA problem-enhancement expert. "
        
        if error_category:
            system_prompt += f"Target this specific error category: {error_category}. "
            
        system_prompt += f"Stay on topic ({topic_tag}) — do not change the underlying concept. "
        
        if zone == DifficultyZone.MASTERED:
            system_prompt += "The student mastered the prior problem — add one new twist (an edge case, a complexity constraint, or a combined data structure). "
        elif zone == DifficultyZone.LEARNING and last_student_code:
            system_prompt += (
                f"The student's failing code was: \n```c\n{last_student_code}\n```\n"
                "Design a problem that forces them to confront this exact mistake pattern without repeating the same surface problem. "
            )
            
        if extra_context:
            system_prompt += f"Your previous attempt failed verification: {extra_context} — fix this and resubmit. "
            
        system_prompt += (
            f"You MUST return a problem of type '{problem_type}'. "
            "Return the requested JSON schema. If problem_type == 'code', optimal_solution MUST be complete, "
            "compilable ISO C11 that solves the stated problem and passes every entry in test_cases."
        )

        schema = GeneratedProblem.model_json_schema()
        
        response = await self.ollama.generate(
            model=settings.OLLAMA_DEFAULT_MODEL,
            prompt="Generate the next problem based on the provided instructions.",
            system=system_prompt,
            response_schema=schema
        )
        
        if response.success:
            try:
                data = json.loads(response.content)
                # Override these to guarantee they match routing mechanics regardless of LLM hallucination
                data["problem_type"] = problem_type
                data["topic_tag"] = topic_tag
                data["difficulty_hint"] = difficulty_hint
                data["utility_score"] = utility_score
                return GeneratedProblem(**data)
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Failed to parse generation: {e}")
                
        # Graceful fallback object
        return GeneratedProblem(
            problem_type=problem_type,
            topic_tag=topic_tag,
            difficulty_hint=difficulty_hint,
            utility_score=utility_score,
            question="Placeholder problem due to generation failure."
        )

generator_agent = GeneratorAgent(ollama_service)
