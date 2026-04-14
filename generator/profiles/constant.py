"""
Профиль CONSTANT: фиксированный параллелизм на заданное время.
"""
import asyncio
import time
import aiohttp
from typing import List, Callable, Awaitable
from client import Result


async def run(
    base_url: str,
    scenario_fn: Callable,
    duration_sec: int,
    concurrency: int,
) -> List[Result]:
    """
    Запускает `concurrency` параллельных worker-ов на `duration_sec` секунд.
    Каждый worker непрерывно вызывает сценарий, пока не истечёт время.
    """
    results: List[Result] = []
    lock = asyncio.Lock()
    deadline = time.perf_counter() + duration_sec

    async def worker():
        connector = aiohttp.TCPConnector(limit=0)
        timeout = aiohttp.ClientTimeout(total=30)
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            while time.perf_counter() < deadline:
                batch = await scenario_fn(session, base_url)
                async with lock:
                    results.extend(batch)

    await asyncio.gather(*[asyncio.create_task(worker()) for _ in range(concurrency)])
    return results
