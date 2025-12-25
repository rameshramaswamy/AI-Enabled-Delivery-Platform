from openai import AsyncOpenAI
from src.common.config import get_settings

class EmbeddingService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=get_settings().OPENAI_API_KEY)
        self.model = "text-embedding-3-small"

    async def get_embedding(self, text: str) -> list[float]:
        """Generates a 1536-dimension vector for semantic search."""
        response = await self.client.embeddings.create(
            input=[text.replace("\n", " ")],
            model=self.model
        )
        return response.data[0].embedding