import pytest
from src.outreach.orchestration.graph import OutreachOrchestrator

@pytest.mark.asyncio
async def test_drafting_logic():
    orchestrator = OutreachOrchestrator()
    graph = orchestrator.build_graph()
    
    initial_state = {
        "candidate_id": "c_123",
        "candidate_name": "Sarah Developer",
        "job_details": {"title": "Senior Python Architect"},
        "drafts": [],
        "current_status": "starting",
        "reply_text": None,
        "stop_sequence": False
    }
    
    final_state = await graph.ainvoke(initial_state)
    
    assert len(final_state['drafts']) > 0
    assert final_state['current_status'] == 'pending_approval'
    print(f"Generated Draft: {final_state['drafts'][0]['body']}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_drafting_logic())