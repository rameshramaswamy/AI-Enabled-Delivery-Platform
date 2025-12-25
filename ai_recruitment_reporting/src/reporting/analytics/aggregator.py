import pandas as pd
from typing import Dict

class AnalyticsAggregator:
    def __init__(self, db_manager):
        self.db = db_manager

    async def get_weekly_stats(self, job_id: str) -> Dict:
        """
        Aggregates data from Sourcing (Ph2) and Outreach (Ph3).
        In production, this executes SQL joins across candidate_metadata and outreach_state.
        """
        # Mocking aggregated data return
        return {
            "sourced": 120,
            "shortlisted": 45,
            "contacted": 38,
            "replied": 12,
            "interested": 5,
            "objections": ["Salary budget too low", "Remote work required", "Missing tech stack"]
        }