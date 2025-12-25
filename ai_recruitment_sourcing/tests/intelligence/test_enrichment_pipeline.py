import pytest
from src.intelligence.enrichment.orchestrator import EnrichmentOrchestrator

@pytest.mark.asyncio
async def test_enrichment_logic():
    orchestrator = EnrichmentOrchestrator()
    
    # Mock lead from a Sourcing Agent
    raw_lead = {
        "name": "Alex Smith",
        "url": "https://github.com/alex-codes",
        "bio": "Senior Dev. 1 year experience in HTML. Love coding."
    }
    
    enriched = await orchestrator.enrich_lead(raw_lead)
    
    print(f"Name: {enriched.full_name}")
    print(f"Normalized Seniority: {enriched.seniority_level}")
    print(f"Skills: {enriched.primary_skills}")

    # Assertions: The normalizer should have corrected 'Senior' to 'Junior' 
    # based on the 1-year experience logic in ProfileNormalizer
    assert enriched.seniority_level == "Junior"
    assert "HTML" in enriched.primary_skills