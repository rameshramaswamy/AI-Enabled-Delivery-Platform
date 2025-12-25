import json
from openai import AsyncOpenAI
from src.common.config import get_settings

class CandidateExtractor:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=get_settings().OPENAI_API_KEY)

    async def extract_structured_data(self, raw_text: str) -> dict:
        """Uses LLM to turn a messy LinkedIn/GitHub bio into structured JSON."""
        prompt = f"""
        Extract professional data from this profile text. 
        Return ONLY a JSON object with:
        - total_years_experience (float)
        - seniority_level (Junior, Mid, Senior, Lead, or Executive)
        - skills (list of strings)
        - current_title (string)
        
        Text: {raw_text}
        """
        
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={ "type": "json_object" }
        )
        return json.loads(response.choices[0].message.content)