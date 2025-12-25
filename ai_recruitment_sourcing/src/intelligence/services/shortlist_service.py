from typing import List, Dict
from datetime import datetime
from src.intelligence.search.vector_retriever import VectorRetriever
from src.intelligence.search.query_expander import QueryExpander
from src.intelligence.ranking.reranker import ProductionReranker
from src.intelligence.ranking.diversity import DiversityRanker
from src.intelligence.ranking.weighted_scorer import WeightedScorer
from src.intelligence.ranking.explainability import MatchExplainer
from src.intelligence.models.api import ShortlistRequest, RankedCandidate
from src.common.logging.logger import logger

class UltimateShortlistService:
    def __init__(
        self, 
        retriever: VectorRetriever,
        expander: QueryExpander,
        reranker: ProductionReranker,
        diversity: DiversityRanker,
        scorer: WeightedScorer,
        explainer: MatchExplainer
    ):
        self.retriever = retriever
        self.expander = expander
        self.reranker = reranker
        self.diversity = diversity
        self.scorer = scorer
        self.explainer = explainer

    async def generate_shortlist(self, request: ShortlistRequest) -> List[Dict]:
        logger.info("shortlist_cycle_start", job_id=request.job_id)

        # 1. Agentic Query Expansion
        # Turns "Java Dev" -> "Java, Spring Boot, Microservices, Backend Engineer"
        expanded_query = await self.expander.expand(request.job_title, request.job_description)

        # 2. Level 1: Hybrid Search (Semantic Vector + Metadata Filtering)
        # Filters by hard constraints like 'Remote' or 'Seniority' at the DB level
        initial_matches = await self.retriever.search_candidates(
            query=expanded_query, 
            requirements=request.requirements,
            top_k=50
        )

        if not initial_matches:
            return []

        # 3. Level 2: Neural Reranking (Cross-Encoder)
        # Handles the deep semantic nuance of the match
        rerank_scores = await self.reranker.rank_batch(request.job_description, initial_matches)
        
        for i, match in enumerate(initial_matches):
            match['semantic_score'] = rerank_scores[i]

        # 4. Diversity Filter (MMR)
        # Prevents "Candidate Groupthink" (e.g., all candidates from one company)
        query_vec = await self.retriever.embedder.get_embedding(expanded_query)
        cand_vecs = [m['vector'] for m in initial_matches]
        diverse_indices = self.diversity.re_rank_diverse(query_vec, cand_vecs, top_k=20)
        diverse_matches = [initial_matches[i] for i in diverse_indices]

        # 5. Final Weighting & Temporal Decay
        final_shortlist = []
        for match in diverse_matches:
            # Weighted Scoring (Semantic + Salary + Experience)
            base_score = self.scorer.compute_final_score(
                semantic_score=match['semantic_score'],
                candidate_data=match['metadata'],
                requirements=request.requirements
            )

            # Apply Recency Decay (Prefer candidates updated recently)
            final_score = self.scorer.apply_temporal_decay(
                base_score, 
                match['metadata'].get('last_updated', datetime.utcnow())
            )
            
            final_shortlist.append({
                "candidate": match['metadata'],
                "score": final_score
            })

        # Sort by final score
        final_shortlist.sort(key=lambda x: x['score'], reverse=True)
        top_results = final_shortlist[:request.limit]

        # 6. Explainability (XAI) for the Top 5
        # Generates human-readable "Why this match" for the recruiter
        for res in top_results[:5]:
            res['rationale'] = await self.explainer.generate_rationale(
                request.job_description, 
                str(res['candidate'])
            )

        logger.info("shortlist_cycle_complete", job_id=request.job_id, count=len(top_results))
        return top_results