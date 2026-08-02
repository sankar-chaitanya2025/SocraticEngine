import json
import logging
import re
from typing import Optional, Literal
from pydantic import BaseModel
from app.models.execution import ExecutionResult, ExecutionStatus
from app.services.ollama import OllamaService, ollama_service
from app.schemas.teacher import TeacherEvaluation
from app.core.config import settings

logger = logging.getLogger(__name__)

def deterministic_precheck(result: ExecutionResult) -> Optional[Literal["Syntax", "Logic", "Memory", "Complexity"]]:
    if result.status == ExecutionStatus.COMPILE_ERROR or (result.exit_code != 0 and "error:" in result.stderr.lower()):
        return "Syntax"
    if result.status == ExecutionStatus.MEMORY_LIMIT_EXCEEDED or "segmentation fault" in result.stderr.lower():
        return "Memory"
    if result.status == ExecutionStatus.TIMEOUT:
        return "Complexity"
    return None

class SocraticFeedbackOnly(BaseModel):
    socratic_feedback: str

class TeacherAgent:
    def __init__(self, ollama: OllamaService):
        self.ollama = ollama

    def _strip_code_blocks(self, feedback: str) -> str:
        """Strip fenced code blocks that are longer than 2 lines."""
        def replacer(match):
            block = match.group(0)
            lines = block.strip().split('\n')
            # ```\n line1 \n line2 \n``` is 4 lines minimum for 2 lines of code
            if len(lines) > 4:
                logger.warning("Stripped LLM-generated code block > 2 lines.")
                return "[Code block removed to encourage independent problem solving]"
            return block
        
        return re.sub(r'```.*?```', replacer, feedback, flags=re.DOTALL)

    async def evaluate(self, problem_statement: str, student_code: str,
                       reference_solution: str, result: ExecutionResult) -> TeacherEvaluation:
        
        precheck = deterministic_precheck(result)
        
        system_prompt = (
            "You are a Socratic C/DSA teaching assistant. You NEVER show corrected code or "
            "state the direct fix. Ask 1-3 pointed diagnostic questions, or name the exact "
            "faulty step (e.g. 'look at your loop bound on line 4'), that lead the student "
            "to discover the bug themselves. Return only the requested JSON schema."
        )
        
        if precheck is not None:
            # Error is deterministically known; ask only for feedback
            prompt = (
                f"Problem: {problem_statement}\n\n"
                f"Student Code:\n```c\n{student_code}\n```\n\n"
                f"Execution Output (Stderr):\n{result.stderr}\n\n"
                f"The code failed with a {precheck} error. "
                "Provide Socratic feedback to guide the student to the fix without giving them the code."
            )
            schema = SocraticFeedbackOnly.model_json_schema()
            
            response = await self.ollama.generate(
                model=settings.OLLAMA_DEFAULT_MODEL,
                prompt=prompt,
                system=system_prompt,
                response_schema=schema
            )
            
            if response.success:
                try:
                    feedback_dict = json.loads(response.content)
                    feedback_text = feedback_dict.get("socratic_feedback", "Please review the compiler/execution errors carefully.")
                except json.JSONDecodeError:
                    feedback_text = "Please review the compiler/execution errors carefully."
            else:
                feedback_text = "Please review your code logic and syntax carefully."
                
            feedback_text = self._strip_code_blocks(feedback_text)
            return TeacherEvaluation(
                is_correct=False,
                error_category=precheck,
                socratic_feedback=feedback_text
            )
            
        else:
            # Ambiguous correctness/logic error; delegate entirely to LLM
            prompt = (
                f"Problem: {problem_statement}\n\n"
                f"Reference Solution (For your context only, DO NOT SHARE):\n```c\n{reference_solution}\n```\n\n"
                f"Student Code:\n```c\n{student_code}\n```\n\n"
                f"Execution Stdout:\n{result.stdout}\n\n"
                f"Execution Stderr:\n{result.stderr}\n\n"
                "Evaluate the student's code. Determine if it is fully correct (`is_correct`). "
                "If not, provide the `error_category` (most likely 'Logic') and give Socratic feedback. "
                "If it IS correct, leave socratic_feedback as a brief congratulatory message."
            )
            schema = TeacherEvaluation.model_json_schema()
            
            response = await self.ollama.generate(
                model=settings.OLLAMA_DEFAULT_MODEL,
                prompt=prompt,
                system=system_prompt,
                response_schema=schema
            )
            
            if response.success:
                try:
                    eval_dict = json.loads(response.content)
                    feedback_text = self._strip_code_blocks(eval_dict.get("socratic_feedback", ""))
                    return TeacherEvaluation(
                        is_correct=eval_dict.get("is_correct", False),
                        error_category=eval_dict.get("error_category", "Logic"), # type: ignore
                        socratic_feedback=feedback_text
                    )
                except json.JSONDecodeError:
                    pass
                    
            return TeacherEvaluation(
                is_correct=False,
                error_category="Logic",
                socratic_feedback="Unable to evaluate at this time. Please check your logic against the problem requirements."
            )

teacher_agent = TeacherAgent(ollama_service)
