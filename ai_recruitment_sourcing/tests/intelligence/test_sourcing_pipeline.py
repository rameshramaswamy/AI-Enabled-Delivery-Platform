import pytest
from src.intelligence.search.vector_retriever import VectorRetriever
from src.intelligence.ranking.reranker import ReRankingEngine

@pytest.mark.asyncio
async def test_end_to_end_ranking():
    # Setup
    retriever = VectorRetriever(api_key="mock", index_name="candidates")
    ranker = ReRankingEngine()
    
    jd = "Senior Python Engineer with experience in FastAPI and Pinecone."
    
    # Step 1: Level 1 Search (Vector)
    # Mocking retriever response for the testbed
    top_50_candidates = [
        {"id": "cand_1", "text": "I build Python APIs using Flask."},
        {"id": "cand_2", "text": "Expert in FastAPI, Pinecone, and vector search."},
    ]
    
    # Step 2: Level 2 Re-ranking (Cross-Encoder)
    candidate_texts = [c["text"] for c in top_50_candidates]
    refined_scores = ranker.compute_scores(jd, candidate_texts)
    
    # Combine and Sort
    final_shortlist = sorted(
        zip(top_50_candidates, refined_scores), 
        key=lambda x: x[1], 
        reverse=True
    )
    
    # Assertions
    assert final_shortlist[0][0]["id"] == "cand_2" # cand_2 is a better semantic match
    print(f"Top Candidate: {final_shortlist[0][0]['id']} with score {final_shortlist[0][1]}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_end_to_end_ranking())