import pytest
import asyncio
from src.outreach.orchestration.graph import OutreachOrchestrator
from src.outreach.connectors.dispatcher import OutreachDispatcher

@pytest.mark.asyncio
async def test_hitl_full_cycle():
    # Setup Mocks
    dispatcher = OutreachDispatcher(connectors={"email": MagicMockConnector()})
    orchestrator = OutreachOrchestrator(dispatcher, MockDrafter())
    graph = orchestrator.build_graph()
    
    config = {"configurable": {"thread_id": "test_run_1"}}
    
    # 1. Start Graph - It will stop at the breakpoint
    initial_input = {"candidate_name": "John Doe", "candidate_id": "j_1", "job_details": {"title": "Eng"}}
    await graph.ainvoke(initial_input, config)
    
    # Verify it's paused
    state = await graph.aget_state(config)
    assert state.next[0] == "sending" # Next node waiting is 'sending'
    assert state.values['current_status'] == 'pending_review'
    
    # 2. Simulate Human Approval via API
    await graph.aupdate_state(config, {"drafts": [{"channel": "email", "body": "Approved Body", "is_approved": True}]})
    
    # 3. Resume
    await graph.ainvoke(None, config)
    
    # Verify final state
    final_state = await graph.aget_state(config)
    assert final_state.values['current_status'] == 'sent'