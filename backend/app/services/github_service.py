import httpx

async def fetch_repo_code(repo_url: str):

    api_url = repo_url.replace("github.com", "api.github.com/repos")

    async with httpx.AsyncClient() as client:
        response = await client.get(api_url)
        return response.json()
