from pinecone import Pinecone
from src.intelligence.embeddings.service import EmbeddingService

class VectorRetriever:
    def __init__(self, api_key: str, index_name: str):
        self.pc = Pinecone(api_key=api_key)
        self.index = self.pc.Index(index_name)
        self.embedder = EmbeddingService()

    async def search_candidates(self, job_description: str, requirements: JobRequirements, top_k: int = 50):
        # 1. Create a "Hard Filter" from requirements (e.g., must have specific skills)
        # This uses Pinecone/VectorDB metadata filtering for exact keyword matches
        filter_dict = {
            "primary_skills": {"$in": requirements.required_skills},
            "seniority_level": {"$eq": requirements.target_seniority}
        }

        query_vector = await self.embedder.get_embedding(job_description)
        
        # 2. Hybrid Query: Vector + Hard Metadata Filter
        results = self.index.query(
            vector=query_vector,
            filter=filter_dict, # Optimization: Pre-filtering significantly improves relevance
            top_k=top_k,
            include_metadata=True
        )
        return results