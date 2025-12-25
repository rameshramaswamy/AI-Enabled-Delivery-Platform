from src.reporting.models.intelligence import RoleRisk, RiskLevel, PlacementForecast
from src.reporting.models.reports import FunnelMetrics

class DecisionIntelligenceEngine:
    def __init__(self):
        # In production, these thresholds are tuned via historical ML data
        self.MIN_FLOW_THRESHOLD = 5  # Min interested candidates per week
        self.MAX_STALL_DAYS = 4      # Days without status change is a risk

    async def analyze_role_health(self, funnel: FunnelMetrics, days_active: int) -> RoleRisk:
        """Determines the risk level of the hiring process."""
        factors = []
        risk_score = 0.0

        # 1. Flow Velocity Check
        velocity = funnel.contacted / max(days_active, 1)
        if velocity < 2.0:
            factors.append("Low outreach velocity")
            risk_score += 0.3

        # 2. Conversion Check (Interest Rate)
        if funnel.contacted > 10 and (funnel.interested / funnel.contacted) < 0.1:
            factors.append("High market rejection rate (Check Salary/Role brand)")
            risk_score += 0.4

        # 3. Decision Delay (Mock check)
        # If client feedback is slow, risk increases
        
        level = RiskLevel.LOW
        if risk_score > 0.6: level = RiskLevel.HIGH
        elif risk_score > 0.3: level = RiskLevel.MEDIUM

        return RoleRisk(level=level, score=min(risk_score, 1.0), factors=factors)

    async def predict_placement(self, funnel: FunnelMetrics) -> PlacementForecast:
        """Predicts the probability and timeline for a successful hire."""
        # Baseline probability calculation
        prob = (funnel.interested * 0.2) + (funnel.interviews_scheduled * 0.4)
        prob = min(prob, 0.95) # Never 100%
        
        return PlacementForecast(
            probability=round(prob, 2),
            estimated_days_to_close=max(14, 45 - int(prob * 30)),
            confidence_interval="High" if funnel.interviews_scheduled > 2 else "Low"
        )