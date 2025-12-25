@router.post("/webhooks/email/inbound")
async def handle_inbound_reply(payload: dict, orchestrator: ProductionOutreachOrchestrator):
    # 1. Extract candidate_id/thread_id from metadata or headers
    thread_id = payload.get("metadata", {}).get("thread_id")
    reply_text = payload.get("text_body")

    # 2. Instantly update the LangGraph state
    config = {"configurable": {"thread_id": thread_id}}
    await orchestrator.graph.update_state(config, {
        "reply_text": reply_text,
        "current_status": "reply_received"
    })

    # 3. Trigger the next node (Classify) immediately
    await orchestrator.graph.ainvoke(None, config)
    return {"status": "processed"}