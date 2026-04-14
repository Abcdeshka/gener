"""
Профиль SPIKE: базовая нагрузка -> резкий всплеск -> возврат к базовой.
"""
import asyncio
import time
import aiohttp
from typing import List, Callable
from client import Result
from profiles import constant


async def run(
    base_url: str,
    scenario_fn: Callable,
    base_users: int,
    spike_users: int,
    base_duration_sec: int,
    spike_duration_sec: int,
    recovery_duration_sec: int,
) -> List[Result]:
    results: List[Result] = []

    # Фаза 1: базовая нагрузка
    r1 = await constant.run(base_url, scenario_fn, base_duration_sec, base_users)
    results.extend(r1)

    # Фаза 2: пик
    r2 = await constant.run(base_url, scenario_fn, spike_duration_sec, spike_users)
    results.extend(r2)

    # Фаза 3: восстановление
    r3 = await constant.run(base_url, scenario_fn, recovery_duration_sec, base_users)
    results.extend(r3)

    return results
