import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class DiversityRanker:
    """Implements Maximal Marginal Relevance (MMR) to ensure a diverse shortlist."""
    
    @staticmethod
    def re_rank_diverse(query_embedding, candidate_embeddings, top_k=10, lambda_param=0.5):
        """
        lambda_param: 1.0 = Pure Relevance, 0.0 = Pure Diversity.
        0.5 is the enterprise sweet spot.
        """
        if not candidate_embeddings: return []
        
        selected_indices = []
        unselected_indices = list(range(len(candidate_embeddings)))
        
        # First one is always the most relevant
        selected_indices.append(np.argmax(cosine_similarity([query_embedding], candidate_embeddings)))
        unselected_indices.remove(selected_indices[0])
        
        while len(selected_indices) < top_k and unselected_indices:
            remaining_embeddings = [candidate_embeddings[i] for i in unselected_indices]
            
            # Relevance to query
            rel_scores = cosine_similarity([query_embedding], remaining_embeddings)[0]
            
            # Similarity to already selected (Diversity)
            div_scores = np.max(cosine_similarity(remaining_embeddings, 
                                                 [candidate_embeddings[i] for i in selected_indices]), axis=1)
            
            # MMR Formula: lambda * Relevance - (1 - lambda) * Max_Similarity_to_Shortlist
            mmr_scores = lambda_param * rel_scores - (1 - lambda_param) * div_scores
            
            best_idx = unselected_indices[np.argmax(mmr_scores)]
            selected_indices.append(best_idx)
            unselected_indices.remove(best_idx)
            
        return selected_indices