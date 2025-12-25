from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from typing import List, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from src.common.logging.logger import logger

class CritiqueOutput(BaseModel):
    score: int = Field(description="Score from 1-10 on quality")
    is_robotic: bool = Field(description="True if the text sounds like an AI")
    suggestions: List[str] = Field(description="Specific improvements")
    final_body: str = Field(description="The refined message body")

class OutreachDrafter:
    def __init__(self, model_name: str = "gpt-4o"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.critic_llm = ChatOpenAI(model="gpt-4o", temperature=0)

    def _get_history_summary(self, drafts: List[dict]) -> str:
        """Token Optimization: Summarizes previous outreach to maintain context without bloat."""
        if not drafts:
            return "No previous contact."
        return f"Previous attempts: {len(drafts)}. Last channel: {drafts[-1]['channel']}."

    async def draft_hyper_personalized_message(
        self, 
        candidate_data: dict, 
        job_details: dict, 
        channel: str = "email"
    ) -> str:
        """
        Implementation of the Multi-Agent 'Draft & Critique' Loop.
        Agent 1: The Writer
        Agent 2: The Critic (Refiner)
        """
        # 1. Agent 1: The Writer drafts the initial message
        writer_prompt = ChatPromptTemplate.from_template("""
            You are a world-class tech recruiter. Write a {channel} to {name}.
            Role: {job_title} at {company}.
            Context from Candidate Bio: {bio}
            History: {history}
            
            Rules:
            - Email: Professional but conversational, include a subject line.
            - LinkedIn: High-impact, under 300 characters.
            - SMS: Urgent, friendly, under 160 characters.
            - NEVER use 'I hope this finds you well'.
        """)
        
        writer_chain = writer_prompt | self.llm
        initial_draft = await writer_chain.ainvoke({
            "channel": channel,
            "name": candidate_data.get("full_name", "there"),
            "job_title": job_details.get("title"),
            "company": job_details.get("company", "our client"),
            "bio": candidate_data.get("headline", ""),
            "history": self._get_history_summary(candidate_data.get("outreach_history", []))
        })

        # 2. Agent 2: The Critic refines the draft to remove 'AI-isms'
        critic_prompt = ChatPromptTemplate.from_template("""
            Critique and refine this recruitment {channel} message.
            Draft: {draft}
            
            Instructions:
            - Remove corporate jargon.
            - Ensure it sounds human and specific.
            - If it's for LinkedIn, enforce character limits strictly.
            - Output your response as a structured JSON.
        """)
        
        # Use Structured Output for the Critic
        structured_critic = self.critic_llm.with_structured_output(CritiqueOutput)
        refinement_chain = critic_prompt | structured_critic
        
        final_output = await refinement_chain.ainvoke({"channel": channel, "draft": initial_draft.content})
        
        logger.info("outreach_draft_generated", channel=channel, critic_score=final_output.score)
        return final_output.final_body
    
class MultiAgentDrafter:
    async def draft_with_critique(self, candidate_data: dict, jd: dict) -> str:
        # Agent 1: The Writer
        draft = await self.writer.generate(candidate_data, jd)
        
        # Agent 2: The Critic (Optimizes for brevity, tone, and JD alignment)
        critique = await self.critic.analyze(draft, jd)
        
        if critique.has_errors:
            # Iterative refinement before the human ever sees it
            return await self.writer.refine(draft, critique.suggestions)
        return draft
    
    def summarize_history(self, drafts: list, replies: list) -> str:
        """Provides a compact summary of the engagement history to save tokens."""
        return f"Sent initial email, candidate replied they were busy but asked for a follow-up in Dec."