from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver 
from src.outreach.models.state import OutreachState
from src.outreach.compliance.governor import ComplianceGovernor
from src.outreach.personalization.classifier import ReplyClassifier
from langgraph.checkpoint.memory import MemorySaver
from src.outreach.models.state import OutreachState
from src.outreach.connectors.dispatcher import OutreachDispatcher
from src.outreach.connectors.scheduling import AppointmentService

class OutreachOrchestrator:
    def __init__(self, dispatcher: OutreachDispatcher, drafter, classifier: ReplyClassifier, db_pool):
        self.dispatcher = dispatcher
        self.drafter = drafter
        self.classifier = classifier
        # MemorySaver acts as the 'Checkpointer' to persist state during human pause
        self.governor = ComplianceGovernor(db_pool)
        self.checkpointer = PostgresSaver(db_pool)

    async def node_draft_message(self, state: OutreachState):
        """AI drafts the personalized message."""
        draft_content = await self.drafter.draft_initial_contact(
            state['candidate_name'], 
            state['job_details']['title'],
            "Bio Context" # Simplified for iteration
        )
        state['drafts'] = [{"channel": "email", "body": draft_content, "is_approved": False}]
        state['current_status'] = 'pending_review'
        return state

    async def node_send_message(self, state: OutreachState):
        """Actual dispatch node with a final compliance check."""
        # Final safety check
        if not await self.governor.is_eligible(state['candidate_id'], "test@email.com"):
            return {"stop_sequence": True, "current_status": "blocked_by_compliance"}

        approved_draft = next((d for d in state['drafts'] if d['is_approved']), None)
        if approved_draft:
            success = await self.dispatcher.dispatch(
                channel=approved_draft['channel'],
                recipient_id=state['candidate_id'],
                body=approved_draft['body']
            )
            return {"current_status": "sent" if success else "failed"}
        return state

    async def node_classify_reply(self, state: OutreachState):
        """Node to handle incoming candidate replies."""
        if not state['reply_text']:
            return {"reply_intent": "none"}
            
        intent = await self.classifier.classify(state['reply_text'])
        
        # Logic based on intent
        stop = False
        if intent in ["interested", "not_a_fit"]:
            stop = True # Sequence ends, human takes over or PII is scrubbed
        # In the LangGraph 'classify' node logic:
        if intent == "interested":
            booking_link = await AppointmentService.get_booking_link(state['recruiter_id'])
            auto_reply = f"Great! Please grab a time on my calendar here: {booking_link}"
            await self.dispatcher.dispatch(channel=state['last_channel'], body=auto_reply, ...)
            
        return {
            "reply_intent": intent, 
            "stop_sequence": stop,
            "current_status": f"handled_{intent}"
        }

    async def node_prepare_followup(self, state: OutreachState):
        """Node to draft a nudge if no reply after X days."""
        if state['followup_count'] >= 2: # Max 2 nudges
            return {"stop_sequence": True, "current_status": "max_followups_reached"}
            
        followup_draft = f"Hi {state['candidate_name']}, just bumping this to see if you had a moment to review the {state['job_details']['title']} role?"
        
        return {
            "drafts": [{"channel": "email", "body": followup_draft, "is_approved": False}],
            "followup_count": state['followup_count'] + 1,
            "current_status": "pending_followup_review"
        }

    def router_after_send(self, state: OutreachState):
        """Decision edge: Wait for reply or trigger follow-up."""
        if state['stop_sequence']:
            return "end"
        if state['reply_text']:
            return "classify"
        return "wait_for_timer" # External worker will re-trigger
    

    async def node_pivot_channel(self, state: OutreachState):
        """Pivots to the next best channel if the primary one fails to engage."""
        current_channel = state['drafts'][-1]['channel']
        
        # Define the waterfall: Email -> LinkedIn -> SMS
        waterfall = {"email": "linkedin", "linkedin": "sms", "sms": None}
        next_channel = waterfall.get(current_channel)
        
        if next_channel:
            # Request a new draft for the new channel
            new_draft = await self.drafter.draft_initial_contact(
                state['candidate_name'], 
                state['job_details']['title'],
                channel=next_channel
            )
            return {
                "drafts": state['drafts'] + [{"channel": next_channel, "body": new_draft, "is_approved": False}],
                "current_status": f"pivoting_to_{next_channel}"
            }
        return {"stop_sequence": True, "current_status": "all_channels_exhausted"}

    def build_graph(self):
        builder = StateGraph(OutreachState)
        
        # Nodes
        builder.add_node("drafting", self.node_draft_message)
        builder.add_node("sending", self.node_send_message)
        builder.add_node("classify", self.node_classify_reply)
        
        # Flow
        builder.set_entry_point("drafting")
        builder.add_edge("drafting", "sending")
        
        # The graph stops before 'sending' for HITL and before 'classify' to wait for reply
        return builder.compile(
            checkpointer=self.checkpointer,
            interrupt_before=["sending", "classify"]
        )