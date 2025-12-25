from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.reporting.models.reports import FunnelMetrics

class NarrativeGenerator:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.5)

    async def generate_client_summary(self, client_name: str, metrics: FunnelMetrics, objections: List[str]) -> str:
        prompt = ChatPromptTemplate.from_template("""
            You are a Senior Delivery Lead in a recruitment firm. 
            Write a professional, concise update for {client_name} regarding their hiring pipeline.
            
            Stats:
            - Sourced: {sourced}
            - Contacted: {contacted}
            - Interested Candidates: {interested}
            
            Candidate Objections: {objections}
            
            Draft a 2-paragraph narrative summary. Paragraph 1 covers progress. 
            Paragraph 2 provides a strategic recommendation based on objections.
            Tone: Data-driven, proactive, and expert.
        """)
        
        chain = prompt | self.llm
        response = await chain.ainvoke({
            "client_name": client_name,
            "sourced": metrics.sourced,
            "contacted": metrics.contacted,
            "interested": metrics.interested,
            "objections": ", ".join(objections)
        })
        return response.content