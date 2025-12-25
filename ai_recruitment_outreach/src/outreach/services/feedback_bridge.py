class IntelligenceFeedbackBridge:
    def __init__(self, vector_store, db_manager):
        self.vector_store = vector_store
        self.db = db_manager

    async def update_from_reply(self, candidate_id: str, reply_text: str):
        """Extracts new facts from a reply to refine future sourcing."""
        # AI extracts facts: "No longer in NYC", "Now a Lead Engineer"
        facts = await self.fact_extractor.extract(reply_text)
        
        # 1. Update relational DB
        await self.db.update_candidate_metadata(candidate_id, facts)
        
        # 2. Trigger re-vectorization in Phase 2
        # This ensures the candidate is ranked correctly for future jobs
        await self.vector_store.reindex_candidate(candidate_id)