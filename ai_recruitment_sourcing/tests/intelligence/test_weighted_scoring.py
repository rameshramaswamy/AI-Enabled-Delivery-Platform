import pytest
from src.intelligence.ranking.weighted_scorer import WeightedScorer
from src.intelligence.models.matching import JobRequirements, ScoringWeights

def test_salary_and_seniority_impact():
    scorer = WeightedScorer()
    reqs = JobRequirements(min_years_experience=10, max_salary=150000, required_skills=["Python"])
    weights = ScoringWeights()

    # Candidate A: Perfect AI Match, but too expensive and too junior
    cand_a = {"years_experience": 5, "salary_expectation": 200000}
    score_a = scorer.compute_final_score(1.0, cand_a, reqs, weights)

    # Candidate B: Good AI Match, perfect salary, perfect seniority
    cand_b = {"years_experience": 12, "salary_expectation": 140000}
    score_b = scorer.compute_final_score(0.8, cand_b, reqs, weights)

    print(f"Cand A (Junior/Exp): {score_a}")
    print(f"Cand B (Senior/Budget): {score_b}")

    # Cand B should win despite lower semantic score
    assert score_b > score_a