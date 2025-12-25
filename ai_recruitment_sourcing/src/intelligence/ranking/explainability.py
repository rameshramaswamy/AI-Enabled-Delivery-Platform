from openai import AsyncOpenAI

class MatchExplainer:
    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)

    @enterprise_retry
    async def generate_rationale(self, jd: str, profile: str) -> list[str]:
        """Generates 3 bullet points explaining the fit."""
        prompt = f"Compare JD and Profile. List 3 specific strengths for this match. Concise.\nJD: {jd[:500]}\nProfile: {profile[:500]}"
        
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100
        )
        bullets = response.choices[0].message.content.split("\n")
        return [b.strip("- ") for b in bullets if b.strip()]