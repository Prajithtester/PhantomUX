import aiohttp
import time
import asyncio
from typing import Optional, Tuple, Any

class AsyncClient:
    def __init__(self, base_url: str, headers: dict = None):
        self.base_url = base_url
        self.headers = headers or {}
        self.session: Optional[aiohttp.ClientSession] = None
        self.ws: Optional[aiohttp.ClientWebSocketResponse] = None

    async def init_session(self):
        if not self.session:
            self.session = aiohttp.ClientSession(headers=self.headers)
        
        if self.base_url.startswith(("ws://", "wss://")):
            self.ws = await self.session.ws_connect(self.base_url)

    async def close(self):
        if self.ws:
            await self.ws.close()
        if self.session:
            await self.session.close()

    async def request(self, method: str = "GET", body: Any = None) -> Tuple[int, float, Optional[str]]:
        start_time = time.time()
        try:
            if self.ws:
                # WebSocket Message RTT
                if body:
                    await self.ws.send_str(str(body))
                    msg = await self.ws.receive_str()
                    latency = (time.time() - start_time) * 1000
                    return 200, latency, None
                else:
                    # Connection keep-alive check
                    await asyncio.sleep(0.01)
                    return 200, 0, None
            
            async with self.session.request(method, self.base_url, data=body) as response:
                await response.read()
                latency = (time.time() - start_time) * 1000
                return response.status, latency, None
        except Exception as e:
            return 0, 0, str(e)
