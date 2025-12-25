class OptimizedVectorStore:
    def __init__(self, index):
        self.index = index
        self.batch = []

    async def add_to_batch(self, vector_data):
        self.batch.append(vector_data)
        if len(self.batch) >= 100: # Threshold for production efficiency
            await self.flush_batch()

    async def flush_batch(self):
        if not self.batch: return
        self.index.upsert(vectors=self.batch)
        self.batch = []