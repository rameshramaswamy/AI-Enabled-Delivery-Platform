from pydantic import BaseModel, Field
from typing import Optional

class JobRequirements(BaseModel):
    min_years_experience: int
    max_salary: int
    required_skills: list[str]
    remote_preferred: bool = True

class ScoringWeights(BaseModel):
    semantic_fit: float = 0.40   # AI match score
    seniority_fit: float = 0.25  # Experience years match
    salary_fit: float = 0.25     # Budget alignment
    availability_fit: float = 0.10 # Immediate vs Notice period