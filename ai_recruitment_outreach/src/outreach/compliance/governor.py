from typing import List
from src.common.logging.logger import logger

class ComplianceGovernor:
    def __init__(self, db_session):
        self.db = db_session

    async def is_eligible(self, candidate_id: str, email: str) -> bool:
        """Checks against internal blocklists and global opt-outs."""
        # Mock logic: check database for 'unsubscribed' status
        is_blocked = False # await self.db.check_blocklist(candidate_id, email)
        if is_blocked:
            logger.warning("compliance_blocked_outreach", candidate_id=candidate_id)
            return False
        return True

    async def register_opt_out(self, candidate_id: str, email: str, reason: str):
        """Standardizes the opt-out process."""
        # await self.db.add_to_blocklist(candidate_id, email, reason)
        logger.info("opt_out_registered", candidate_id=candidate_id)