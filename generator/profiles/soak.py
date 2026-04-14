"""
Профиль SOAK: длительный тест на стабильность (часы).
Параметры аналогичны constant, но время задаётся в минутах.
"""
from profiles import constant
from typing import List, Callable
from client import Result


async def run(
    base_url: str,
    scenario_fn: Callable,
    duration_min: int,
    concurrency: int,
) -> List[Result]:
    return await constant.run(
        base_url=base_url,
        scenario_fn=scenario_fn,
        duration_sec=duration_min * 60,
        concurrency=concurrency,
    )
