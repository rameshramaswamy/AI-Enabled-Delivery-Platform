from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class WorkExperience(BaseModel):
    title: str
    company: str
    start_date: str
    end_date: Optional[str] = "Present"
    description: Optional[str] = None

class EnrichedCandidate(BaseModel):
    candidate_id: str
    full_name: Optional[str] = "Anonymous"
    headline: Optional[str] = None
    total_years_experience: float = 0.0
    seniority_level: str = "Mid" # Junior, Mid, Senior, Lead, Executive
    primary_skills: List[str] = []
    experience_history: List[WorkExperience] = []
    raw_source_url: str
    last_enriched_at: datetime = Field(default_factory=datetime.utcnow)