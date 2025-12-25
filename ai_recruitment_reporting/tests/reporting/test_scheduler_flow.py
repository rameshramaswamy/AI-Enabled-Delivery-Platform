import pytest
from unittest.mock import AsyncMock
from src.reporting.scheduler.worker import ReportingScheduler

@pytest.mark.asyncio
async def test_scheduler_triggers_orchestrator():
    # Setup Mock Orchestrator
    mock_orchestrator = AsyncMock()
    scheduler = ReportingScheduler(mock_orchestrator)
    
    # Run the cycle
    await scheduler.run_weekly_cycle()
    
    # Assertions: Verify orchestrator was called for each active job
    assert mock_orchestrator.generate_and_save_weekly_report.call_count == 2
    print("Scheduler correctly triggered 2 report generations.")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_scheduler_triggers_orchestrator())