import pytest
from src.intelligence.models.api import ShortlistRequest
from src.intelligence.models.matching import JobRequirements

@pytest.mark.asyncio
async def test_shortlist_api_logic():
    # Mocking dependencies for the service
    from unittest.mock import AsyncMock, MagicMock
    
    mock_retriever = AsyncMock()
    mock_retriever.search_candidates.return_value = [
        {"id": "c1", "metadata": {"candidate_id": "c1", "full_name": "Senior Dev", "years_experience": 12, "salary_expectation": 140000, "raw_source_url": "n/a", "primary_skills": ["Python"]}}
    ]
    
    mock_ranker = MagicMock()
    mock_ranker.compute_scores.return_value = [0.95]
    
    # Initialize service with mocks
    from src.intelligence.services.shortlist_service import ShortlistService
    from src.intelligence.ranking.weighted_scorer import WeightedScorer
    
    service = ShortlistService(
        retriever=mock_retriever,
        ranker=mock_ranker,
        scorer=WeightedScorer(),
        enricher=None
    )
    
    # Create Request
    req = ShortlistRequest(
        job_id="job_123",
        job_title="Lead Python Engineer",
        job_description="Looking for an expert in Python and API design.",
        requirements=JobRequirements(min_years_experience=10, max_salary=160000, required_skills=["Python"])
    )
    
    # Execute
    results = await service.generate_shortlist(req)
    
    # Assertions
    assert len(results) > 0
    assert results[0].matching_details.overall_score > 0.8
    assert results[0].profile.full_name == "Senior Dev"
    print(f"Match Result: {results[0].matching_details.dict()}")