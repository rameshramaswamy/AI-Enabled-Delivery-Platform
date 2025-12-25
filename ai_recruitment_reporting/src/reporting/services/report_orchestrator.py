from datetime import datetime, timedelta
from src.reporting.analytics.aggregator import AnalyticsAggregator
from src.reporting.narrative.generator import NarrativeGenerator
from src.reporting.models.reports import WeeklyClientReport, FunnelMetrics, MarketFeedback
from src.common.logging.logger import logger
from src.reporting.analytics.decision_engine import DecisionIntelligenceEngine

class FinalReportOrchestrator:
    def __init__(self, aggregator, narrator, db, decision_engine: DecisionIntelligenceEngine):
        self.aggregator = aggregator
        self.narrator = narrator
        self.db = db
        self.intelligence = decision_engine

    async def generate_full_intelligence_report(self, job_id: str, client_name: str):
        # 1. Gather Basic Data
        stats = await self.aggregator.get_weekly_stats(job_id)
        metrics = FunnelMetrics(**stats)
        
        # 2. Strategic Intelligence (The new layer)
        risk = await self.intelligence.analyze_role_health(metrics, days_active=14)
        forecast = await self.intelligence.predict_placement(metrics)
        
        # 3. AI Synthesis (Updated to include risk in context)
        narrative = await self.narrator.generate_client_summary(
            client_name=client_name,
            metrics=metrics,
            objections=stats.get("objections", [])
            # In prod: pass 'risk' to LLM to explain why the role is stalled
        )
        
        # 4. Save to DB with Intelligence data
        # await self.db.save_report_with_intelligence(...)
        return {
            "job_id": job_id,
            "metrics": metrics,
            "risk": risk,
            "forecast": forecast,
            "narrative": narrative
        }