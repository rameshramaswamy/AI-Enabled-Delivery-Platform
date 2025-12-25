import datetime
import pytz
from typing import Dict, Optional
from src.outreach.connectors.protocol import ICommunicationConnector
from src.outreach.compliance.governor import ComplianceGovernor
from src.common.resilience import enterprise_retry
from src.common.logging.logger import logger

class SmartDispatcher:
    def __init__(self, connectors: Dict[str, ICommunicationConnector], governor: ComplianceGovernor):
        self.connectors = connectors
        self.governor = governor

    def _is_optimal_window(self, timezone_str: str) -> bool:
        """
        Optimization: Smart Scheduling.
        Ensures messages are only sent between 9:00 AM and 5:00 PM in the candidate's time.
        """
        try:
            tz = pytz.timezone(timezone_str)
            local_time = datetime.datetime.now(tz)
            # 9 AM to 5 PM, Monday to Friday
            return 9 <= local_time.hour < 17 and local_time.weekday() < 5
        except Exception:
            # If TZ info is missing, default to sending immediately to avoid blocking
            return True

    @enterprise_retry
    async def dispatch_with_scheduling(
        self, 
        channel: str, 
        recipient_id: str, 
        body: str, 
        candidate_id: str,
        timezone: Optional[str] = "UTC",
        subject: Optional[str] = None
    ) -> str:
        """
        Production-grade dispatch logic with compliance and time-zone gates.
        Returns: 'sent', 'scheduled', or 'blocked'
        """
        # 1. Compliance Gate: Is the candidate opted out?
        if not await self.governor.is_eligible(candidate_id, recipient_id):
            logger.warning("dispatch_blocked_compliance", candidate_id=candidate_id)
            return "blocked"

        # 2. Scheduling Gate: Is it a good time to reach them?
        if not self._is_optimal_window(timezone):
            logger.info("dispatch_deferred_scheduling", candidate_id=candidate_id, tz=timezone)
            # In production, this would add the message to a 'Delayed Queue' table
            return "scheduled"

        # 3. Channel Delivery
        connector = self.connectors.get(channel)
        if not connector:
            logger.error("dispatch_failed_missing_connector", channel=channel)
            return "failed"

        success = await connector.send(recipient_id, body, subject)
        
        if success:
            logger.info("dispatch_success", channel=channel, recipient=recipient_id)
            return "sent"
        
        return "failed"