from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.common.logging.logger import logger

class ReplyClassifier:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    async def classify(self, reply_text: str) -> str:
        prompt = ChatPromptTemplate.from_template("""
            You are a recruitment coordinator. Classify this candidate reply into exactly one category:
            - 'interested': Candidate wants to talk or shared availability.
            - 'later': Candidate is busy now but wants a check-in in the future (3-6 months).
            - 'not_a_fit': Candidate is not interested or asked to be removed.
            
            Reply: "{reply}"
            Category:
        """)
        
        chain = prompt | self.llm
        try:
            response = await chain.ainvoke({"reply": reply_text})
            category = response.content.lower().strip()
            return category if category in ["interested", "later", "not_a_fit"] else "none"
        except Exception as e:
            logger.error("classification_error", error=str(e))
            return "none"