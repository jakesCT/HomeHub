import aiohttp


class AuthError(Exception):
    pass


class HomeHubError(Exception):
    pass


class HomeHubClient:
    def __init__(self, session, url, key):
        self._session = session
        self._url = url.rstrip("/")
        self._headers = {"Authorization": f"Bearer {key}"}

    async def _request(self, method, path, **kwargs):
        try:
            async with self._session.request(
                method, f"{self._url}/api/v1{path}", headers=self._headers,
                timeout=aiohttp.ClientTimeout(total=15), allow_redirects=False, **kwargs,
            ) as response:
                if response.status == 401:
                    raise AuthError
                if response.status == 409:
                    return None
                if response.status != 200:
                    raise HomeHubError(f"HomeHub returned {response.status}")
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as error:
            raise HomeHubError(str(error) or "Could not reach HomeHub") from error

    async def home(self):
        data = await self._request("GET", "/home")
        if not isinstance(data, dict) or "home" not in data:
            raise HomeHubError("That address is not a HomeHub site")
        return data

    async def sensors(self, data):
        await self._request("POST", "/sensors", json=data)

    async def done(self, task_id, due):
        await self._request("POST", f"/tasks/{task_id}/done", json={"due": due})
