from typing import Literal
from pydantic import BaseModel

class TeacherEvaluation(BaseModel):
    is_correct: bool
    error_category: Literal["Syntax", "Logic", "Memory", "Complexity"]
    socratic_feedback: str
