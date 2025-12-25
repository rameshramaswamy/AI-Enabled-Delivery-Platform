from src.intelligence.ranking.weighted_scorer import WeightedScorer
from src.intelligence.ranking.reranker import ReRankingEngine

class SourcingOrchestrator:
    def __init__(self, agents: list, ranker: ReRankingEngine, scorer: WeightedScorer):
        self.agents = agents
        self.ranker = ranker
        self.scorer = scorer

    async def run_delivery_cycle(self, jd_text: str, reqs: JobRequirements):
        # 1. External Discovery
        raw_leads = []
        for agent in self.agents:
            leads = await agent.find_candidates(jd_text)
            raw_leads.extend(leads)
        
        # 2. Semantic Ranking (Assume leads are enriched with text)
        candidate_texts = [l.get("profile_summary", "") for l in raw_leads]
        semantic_scores = self.ranker.compute_scores(jd_text, candidate_texts)
        
        # 3. Hard Logic Scoring
        final_list = []
        for lead, s_score in zip(raw_leads, semantic_scores):
            # This is where we combine AI with Salary/Experience logic
            total_score = self.scorer.compute_final_score(
                semantic_score=s_score,
                candidate_data=lead, # e.g., {'years_experience': 5, 'salary_expectation': 120000}
                requirements=reqs,
                weights=ScoringWeights()
            )
            final_list.append({**lead, "total_score": total_score})
            
        return sorted(final_list, key=lambda x: x["total_score"], reverse=True)