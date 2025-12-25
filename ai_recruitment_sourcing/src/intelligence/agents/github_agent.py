import httpx
from src.intelligence.agents.researcher import ISourcingAgent

class GitHubSourcingAgent(ISourcingAgent):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.github.com/search/users"

    async def find_candidates(self, query: str):
        headers = {"Authorization": f"token {self.api_key}"}
        params = {"q": f"{query} location:USA", "per_page": 10}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(self.base_url, params=params, headers=headers)
            if response.status_code != 200:
                return []
            
            items = response.json().get("items", [])
            return [{"id": i["login"], "source": "github", "url": i["html_url"]} for i in items]