from sqlalchemy import Column, String, DateTime, JSON
from src.core.storage.database import Base
from datetime import datetime
import uuid

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    action = Column(String) # e.g., "CANDIDATE_INGESTED", "PII_MASKED"
    actor_id = Column(String) # Recruiter ID or System ID
    target_id = Column(String) # Candidate ID
    timestamp = Column(DateTime, default=datetime.utcnow)
    metadata_json = Column(JSON)

# Add to DatabaseManager
async def log_event(self, action: str, actor_id: str, target_id: str, meta: dict = None):
    async with self.session_factory() as session:
        log = AuditLog(action=action, actor_id=actor_id, target_id=target_id, metadata_json=meta)
        session.add(log)
        await session.commit()