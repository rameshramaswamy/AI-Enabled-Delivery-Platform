import asyncio
from src.reporting.services.report_orchestrator import ReportOrchestrator
from src.common.logging.logger import logger

class ReportingScheduler:
    def __init__(self, orchestrator: ReportOrchestrator):
        self.orchestrator = orchestrator

    async def run_weekly_cycle(self):
        """
        The 'Monday Morning' Automation.
        Finds all active jobs and generates their client reports.
        """
        logger.info("weekly_reporting_cycle_initiated")
        
        # 1. Fetch all active jobs (In prod, query Postgres)
        active_jobs = [
            {"id": "job_1", "client": "TechCorp"},
            {"id": "job_2", "client": "FinLeap"}
        ]
        
        tasks = []
        for job in active_jobs:
            tasks.append(
                self.orchestrator.generate_and_save_weekly_report(
                    job_id=job["id"], 
                    client_name=job["client"]
                )
            )
        
        # Run all generations in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, res in enumerate(results):
            if isinstance(res, Exception):
                logger.error("report_generation_failed", job=active_jobs[i]["id"], error=str(res))
                
        logger.info("weekly_reporting_cycle_finished", count=len(active_jobs))