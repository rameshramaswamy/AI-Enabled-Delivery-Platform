from openai import AsyncOpenAI

class QueryExpander:
    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)

    async def expand(self, job_title: str, job_description: str) -> str:
        """Expands a JD into a rich semantic string of synonyms and related technologies."""
        prompt = f"Identify core tech stack, synonyms for title, and related skills for: {job_title}. Description: {job_description[:300]}"
        
        # Reasoning: "If they need React, they might be listed under 'Product Engineer' or 'UI Architect'"
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": "You are a senior technical sourcer."},
                      {"role": "user", "content": prompt}]
        )
        return f"{job_title} {response.choices[0].message.content}"