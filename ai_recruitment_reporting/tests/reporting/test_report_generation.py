import pytest
from src.reporting.models.reports import FunnelMetrics
from src.reporting.narrative.generator import NarrativeGenerator

@pytest.mark.asyncio
async def test_narrative_synthesis():
    generator = NarrativeGenerator()
    metrics = FunnelMetrics(
        sourced=100, shortlisted=40, contacted=30, 
        replied=10, interested=4, interviews_scheduled=2
    )
    objections = ["Salary is 10k below market", "Wants fully remote"]
    
    summary = await generator.generate_client_summary("Tech Corp", metrics, objections)
    
    assert "Tech Corp" in summary
    assert len(summary) > 50
    print(f"Generated Client Summary:\n{summary}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_narrative_synthesis())