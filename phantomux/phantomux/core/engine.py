import asyncio
import time
import math
import aiohttp
from typing import List, Dict, Optional, Any
from .client import AsyncClient
from .metrics import MetricsCollector

from rich.console import Console
console = Console()

class TokenBucket:
    def __init__(self, rate: float):
        self.rate = rate  # tokens per second
        self.capacity = rate
        self.tokens = rate
        self.last_update = time.time()

    async def consume(self):
        if self.rate <= 0:
            return

        while True:
            now = time.time()
            elapsed = now - self.last_update
            self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
            self.last_update = now

            if self.tokens >= 1:
                self.tokens -= 1
                return
            await asyncio.sleep(1/self.rate)

class LoadEngine:
    def __init__(
        self, 
        target_url: str, 
        users: int, 
        duration: int, 
        rps: float = 0,
        ramp_duration: int = 0,
        method: str = "GET",
        headers: Dict = None,
        body: Any = None
    ):
        self.target_url = target_url
        self.users = users
        self.duration = duration
        self.rps = rps
        self.ramp_duration = ramp_duration
        self.method = method
        self.headers = headers or {}
        self.body = body
        
        self.metrics = MetricsCollector()
        self.client = AsyncClient(self.target_url, headers=self.headers)
        self.running = False
        self.bucket = TokenBucket(rps) if rps > 0 else None

    async def _worker(self, user_id: int, delay: float):
        """Single virtual user loop."""
        await asyncio.sleep(delay)
        
        end_time = time.time() + self.duration
        
        async with aiohttp.ClientSession() as session:
            # We don't use self.client.session here because we want 
            # independent sessions per user for true simulation if needed, 
            # or we could use the pooled client. 
            # For scale, aiohttp handles pooling better if we share the session.
            pass

        # Use the centralized client for better management
        while time.time() < end_time and self.running:
            if self.bucket:
                await self.bucket.consume()
            
            start = time.time()
            try:
                status, latency, error = await self.client.request(
                    method=self.method, 
                    body=self.body
                )
            except Exception as e:
                status, latency, error = 0, 0, str(e)
            
            self.metrics.add_sample(latency, status, error)
            
            if self.rps <= 0:
                await asyncio.sleep(0) 

    async def start(self):
        self.running = True
        await self.client.init_session()
        
        is_ws = self.target_url.startswith(("ws://", "wss://"))
        protocol_display = "[bold blue]WebSocket[/]" if is_ws else "[bold green]REST API[/]"
        console.print(f"[*] Detected Protocol: {protocol_display}")
        
        workers = []
        for i in range(self.users):
            # Calculate delay for ramp-up
            delay = (self.ramp_duration / self.users) * i if self.ramp_duration > 0 else 0
            workers.append(self._worker(i, delay))
        
        await asyncio.gather(*workers)
        self.running = False
        await self.client.close()
