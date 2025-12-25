from fastapi import APIRouter, HTTPException
from src.outreach.orchestration.graph import OutreachOrchestrator
from pydantic import BaseModel
from src.intelligence.storage.database import DatabaseManager 

router = APIRouter(prefix="/v1/outreach")

class ApprovalRequest(BaseModel):
    thread_id: str # The unique ID of the outreach journey
    approved_body: str
    channel: str = "email"

@router.get("/pending/{thread_id}")
async def get_pending_draft(thread_id: str, orchestrator: OutreachOrchestrator):
    config = {"configurable": {"thread_id": thread_id}}
    state = await orchestrator.graph.get_state(config)
    if not state.values:
        raise HTTPException(status_code=404, detail="Outreach thread not found")
    return state.values['drafts']

@router.post("/approve")
async def approve_and_send(req: ApprovalRequest, orchestrator: ProductionOutreachOrchestrator):
    config = {"configurable": {"thread_id": req.thread_id}}
    
    # 1. Audit Log: Who approved this?
    await DatabaseManager().log_event(
        action="OUTREACH_APPROVED",
        actor_id="recruiter_123",
        target_id=req.thread_id,
        meta={"channel": req.channel}
    )
    
    # 2. Update State
    await orchestrator.graph.update_state(config, {
        "drafts": [{"channel": req.channel, "body": req.approved_body, "is_approved": True}],
        "current_status": "approved_by_human"
    })
    
    # 3. Resume (The graph moves to 'sending' node)
    await orchestrator.graph.ainvoke(None, config)
    
    return {"status": "processing"}