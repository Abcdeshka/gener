"""
Профиль RAMP: линейное увеличение числа пользователей.

start_users -> end_users за ramp_duration_sec,
затем держит максимум ещё hold_duration_sec.
"""
import asyncio
import time
import aiohttp
from typing import List, Callable
from client import Result


async def run(
    base_url: str,
    scenario_fn: Callable,
    start_users: int,
    end_users: int,
    ramp_duration_sec: int,
    hold_duration_sec: int = 0,
) -> List[Result]:
    results: List[Result] = []
    lock = asyncio.Lock()
    stop_event = asyncio.Event()
    active_tasks: List[asyncio.Task] = []

    async def worker():
        connector = aiohttp.TCPConnector(limit=0)
        timeout = aiohttp.ClientTimeout(total=30)
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            while not stop_event.is_set():
                batch = await scenario_fn(session, base_url)
                async with lock:
                    results.extend(batch)

    async def spawn(n: int):
        for _ in range(n):
            t = asyncio.create_task(worker())
            active_tasks.append(t)

    # Постепенно добавляем пользователей
    total_steps = end_users - start_users
    step_interval = ramp_duration_sec / max(total_steps, 1)

    await spawn(start_users)
    for _ in range(total_steps):
        await asyncio.sleep(step_interval)
        await spawn(1)

    if hold_duration_sec > 0:
        await asyncio.sleep(hold_duration_sec)

    stop_event.set()
    await asyncio.gather(*active_tasks, return_exceptions=True)
    return results
