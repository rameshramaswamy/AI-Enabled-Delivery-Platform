from pydantic import BaseModel
from typing import List, Literal
from enum import Enum

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class RoleRisk(BaseModel):
    level: RiskLevel
    score: float  # 0.0 to 1.0
    factors: List[str]  # e.g., ["Low applicant flow", "Slow client feedback"]

class PlacementForecast(BaseModel):
    probability: float  # e.g., 0.75
    estimated_days_to_close: int
    confidence_interval: str # e.g., "+/- 5 days"