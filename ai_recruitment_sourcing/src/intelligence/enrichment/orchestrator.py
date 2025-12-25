import uuid
from src.intelligence.enrichment.extractor import CandidateExtractor
from src.intelligence.enrichment.normalizer import ProfileNormalizer
from src.intelligence.models.candidate import EnrichedCandidate

class EnrichmentOrchestrator:
    def __init__(self):
        self.extractor = CandidateExtractor()
        self.normalizer = ProfileNormalizer()

    async def enrich_lead(self, raw_lead: dict) -> EnrichedCandidate:
        # 1. Extract raw text from the lead (e.g., from GitHub bio or LinkedIn summary)
        raw_text = raw_lead.get("profile_summary") or raw_lead.get("bio") or ""
        
        # 2. Call AI Extractor
        structured_info = await self.extractor.extract_structured_data(raw_text)
        
        # 3. Normalize Data
        final_seniority = self.normalizer.normalize_seniority(
            structured_info.get("total_years_experience", 0),
            structured_info.get("seniority_level", "Mid")
        )

        # 4. Construct Enriched Profile
        return EnrichedCandidate(
            candidate_id=str(uuid.uuid4()),
            full_name=raw_lead.get("name"),
            headline=structured_info.get("current_title"),
            total_years_experience=structured_info.get("total_years_experience", 0.0),
            seniority_level=final_seniority,
            primary_skills=structured_info.get("skills", []),
            raw_source_url=raw_lead.get("url", "N/A")
            
        )

    async def tiered_enrichment(self, raw_leads: list):
        # Tier 1: Cheap model for all 100 leads
        pre_screened = await self.mini_extractor.batch_extract(raw_leads)
        
        # Tier 2: Expensive model only for the top 10 after initial ranking
        top_candidates = self._get_top_n(pre_screened, 10)
        fully_enriched = await self.premium_extractor.deep_analyze(top_candidates)
        
        return fully_enriched