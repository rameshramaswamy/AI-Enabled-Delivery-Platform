from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class FunnelMetrics(BaseModel):
    sourced: int
    shortlisted: int
    contacted: int
    replied: int
    interested: int
    interviews_scheduled: int

class MarketFeedback(BaseModel):
    top_objections: List[str]
    salary_benchmarking: str # e.g., "Market is 15% higher than budget"
    competitor_insights: Optional[str]

class WeeklyClientReport(BaseModel):
    job_id: str
    client_name: str
    period_start: datetime
    period_end: datetime
    funnel: FunnelMetrics
    narrative_summary: str
    market_feedback: MarketFeedback
    generated_at: datetime = Field(default_factory=datetime.utcnow)