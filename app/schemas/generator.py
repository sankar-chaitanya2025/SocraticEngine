from typing import Literal, Optional, List, Dict
from pydantic import BaseModel

class MCQOption(BaseModel):
    text: str
    is_correct: bool

class GeneratedProblem(BaseModel):
    problem_type: Literal["mcq", "code"]
    topic_tag: str
    difficulty_hint: Literal["harder_variant", "targeted_remediation", "remedial_bypass"]
    utility_score: float
    question: str
    options: Optional[List[MCQOption]] = None
    starter_code: Optional[str] = None
    optimal_solution: Optional[str] = None
    test_cases: Optional[List[Dict[str, str]]] = None
