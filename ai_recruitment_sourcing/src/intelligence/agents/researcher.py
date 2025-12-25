from abc import ABC, abstractmethod

class ISourcingAgent(ABC):
    @abstractmethod
    async def find_candidates(self, query: str): pass

class GitHubSourcingAgent(ISourcingAgent):
    """Specific agent to find developers via GitHub API."""
    async def find_candidates(self, query: str):
        # Implementation logic for GitHub API search
        # Filtering by stars, contributions, and location
        return [{"source": "github", "raw_data": "..."}]

class SourcingOrchestrator:
    def __init__(self, agents: list[ISourcingAgent]):
        self.agents = agents

    async def execute_wide_search(self, search_criteria: str):
        results = []
        for agent in self.agents:
            # Parallel execution in production
            batch = await agent.find_candidates(search_criteria)
            results.extend(batch)
        return results