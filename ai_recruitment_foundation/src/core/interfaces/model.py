from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Optional
from datetime import datetime
import uuid

class CandidateProfile(BaseModel):
    model_config = ConfigDict(frozen=True)
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    raw_content: str
    metadata: Dict[str, str] = {}
    ingested_at: datetime = Field(default_factory=datetime.utcnow)

class AnonymizedProfile(BaseModel):
    id: str
    masked_content: str
    pii_entities_found: int
    expires_at: datetime  # For GDPR TTL