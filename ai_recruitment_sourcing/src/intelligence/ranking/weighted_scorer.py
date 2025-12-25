from src.intelligence.models.matching import JobRequirements, ScoringWeights
from datetime import datetime, timedelta
class WeightedScorer:
    @staticmethod
    def calculate_seniority_score(candidate_years: int, required_years: int) -> float:
        if candidate_years >= required_years:
            return 1.0
        return max(0, candidate_years / required_years)

    @staticmethod
    def calculate_salary_score(candidate_expectation: int, max_budget: int) -> float:
        if candidate_expectation <= max_budget:
            return 1.0
        # Penalty for over-budget: 20% over is 0 score
        diff_percent = (candidate_expectation - max_budget) / max_budget
        return max(0, 1.0 - (diff_percent * 5))

    def compute_final_score(
        self, 
        semantic_score: float, 
        candidate_data: dict, 
        requirements: JobRequirements,
        weights: ScoringWeights
    ) -> float:
        # 1. Normalize Seniority
        s_score = self.calculate_seniority_score(
            candidate_data.get("years_experience", 0), 
            requirements.min_years_experience
        )
        
        # 2. Normalize Salary
        pay_score = self.calculate_salary_score(
            candidate_data.get("salary_expectation", 0), 
            requirements.max_salary
        )

        # 3. Weighted Average
        final = (
            (semantic_score * weights.semantic_fit) +
            (s_score * weights.seniority_fit) +
            (pay_score * weights.salary_fit)
        )
        return round(final, 3)
    
    def apply_temporal_decay(base_score: float, updated_at: datetime) -> float:
        """
        Penalizes candidates not updated in the last 12 months.
        Uses a half-life formula for smooth decay.
        """
        days_since_update = (datetime.utcnow() - updated_at).days
        # Half-life of 365 days
        decay_factor = 0.5 ** (days_since_update / 365)
        
        # We don't want to kill the score, just nudge it.
        # Floor at 0.7x for very old but perfect profiles.
        impacted_score = base_score * max(0.7, decay_factor)
        return round(impacted_score, 3)