from typing import TypedDict, Optional, List, Literal
from pydantic import BaseModel
from datetime import datetime

class MessageDraft(BaseModel):
    channel: str # email, linkedin, sms
    subject: Optional[str] = None
    body: str
    is_approved: bool = False
    version: int = 1

class OutreachState(TypedDict):
    candidate_id: str
    candidate_name: str
    job_details: dict
    drafts: List[MessageDraft]
    current_status: str  # 'drafting', 'pending_approval', 'sent', 'replied'
    reply_text: Optional[str]
    stop_sequence: bool
    reply_text: Optional[str]
    reply_intent: Optional[Literal["interested", "later", "not_a_fit", "unresponsive", "none"]]
    followup_count: int
    next_action_at: Optional[datetime]
    stop_sequence: bool
    variant: str # 'short_direct' or 'story_based'
    metadata: dict # Track open rates, click rates, etc.