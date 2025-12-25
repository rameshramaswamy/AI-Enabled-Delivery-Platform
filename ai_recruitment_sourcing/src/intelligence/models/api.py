from pydantic import BaseModel
from typing import List, Dict
from src.intelligence.models.candidate import EnrichedCandidate
from src.intelligence.models.matching import JobRequirements

class ShortlistRequest(BaseModel):
    job_id: str
    job_title: str
    job_description: str
    requirements: JobRequirements
    limit: int = 10

class MatchExplanation(BaseModel):
    overall_score: float
    semantic_fit: float
    seniority_fit: float
    salary_fit: float
    strengths: List[str]

class RankedCandidate(BaseModel):
    profile: EnrichedCandidate
    matching_details: MatchExplanation