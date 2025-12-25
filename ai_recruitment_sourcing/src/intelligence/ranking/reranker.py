import asyncio
import hashlib
import redis.asyncio as redis
from typing import List, Dict
from sentence_transformers import CrossEncoder
from src.common.resilience import enterprise_retry
from src.common.logging.logger import logger

class ProductionReranker:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        # ms-marco-MiniLM provides the best balance of speed and accuracy for recruitment
        self.model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
        self.cache = redis.from_url(redis_url, decode_responses=True)

    def _generate_cache_key(self, jd_text: str, profile_text: str) -> str:
        """Creates a unique hash for the JD-Profile pair."""
        combined = f"{jd_text[:500]}|{profile_text[:500]}"
        return f"rank:{hashlib.sha256(combined.encode()).hexdigest()}"

    def _strip_bias_proxies(self, text: str) -> str:
        """
        Compliance Optimization: Strips potential proxy variables (years, specific dates)
        to ensure the neural model focuses on skills/impact rather than age.
        """
        import re
        # Remove years (e.g., 1990, 2010) and dates
        return re.sub(r'\b(19|20)\d{2}\b', '[YEAR]', text)

    @enterprise_retry
    async def rank_batch(self, jd_text: str, candidates: List[Dict]) -> List[float]:
        """
        Ranks a batch of candidates against a JD. 
        Uses Redis to skip already-calculated pairs.
        """
        jd_clean = self._strip_bias_proxies(jd_text)
        scores = [0.0] * len(candidates)
        to_predict_indices = []
        pairs_to_predict = []

        # 1. Check Cache
        for i, cand in enumerate(candidates):
            profile_clean = self._strip_bias_proxies(cand.get('text', ''))
            cache_key = self._generate_cache_key(jd_clean, profile_clean)
            
            cached_score = await self.cache.get(cache_key)
            if cached_score:
                scores[i] = float(cached_score)
            else:
                to_predict_indices.append(i)
                pairs_to_predict.append([jd_clean, profile_clean])

        # 2. Batch Inference (Offloaded to threadpool as it's CPU bound)
        if pairs_to_predict:
            logger.info("rerank_inference_start", count=len(pairs_to_predict))
            loop = asyncio.get_event_loop()
            predicted_scores = await loop.run_in_executor(
                None, self.model.predict, pairs_to_predict
            )

            # 3. Update scores and Cache results
            for idx, pred_score in zip(to_predict_indices, predicted_scores):
                scores[idx] = float(pred_score)
                # Cache for 48 hours
                profile_clean = self._strip_bias_proxies(candidates[idx].get('text', ''))
                cache_key = self._generate_cache_key(jd_clean, profile_clean)
                await self.cache.setex(cache_key, 172800, float(pred_score))

        return scores