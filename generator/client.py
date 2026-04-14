"""
Низкоуровневый HTTP-клиент.
Возвращает словарь Result с метриками одного запроса.
"""
import time
import aiohttp
from dataclasses import dataclass, field
from typing import Optional, Any


@dataclass
class Result:
    ok: bool
    status: int
    latency: float        # секунды
    bytes_recv: int
    method: str
    path: str
    scenario: str = ""
    error: Optional[str] = None
    ts: float = field(default_factory=time.time)


async def request(
    session: aiohttp.ClientSession,
    method: str,
    url: str,
    scenario: str = "",
    **kwargs: Any,
) -> Result:
    t0 = time.perf_counter()
    try:
        async with session.request(method, url, **kwargs) as resp:
            body = await resp.read()
            latency = time.perf_counter() - t0
            return Result(
                ok=200 <= resp.status < 400,
                status=resp.status,
                latency=latency,
                bytes_recv=len(body),
                method=method,
                path=resp.url.path,
                scenario=scenario,
            )
    except Exception as exc:
        latency = time.perf_counter() - t0
        return Result(
            ok=False,
            status=0,
            latency=latency,
            bytes_recv=0,
            method=method,
            path=url,
            scenario=scenario,
            error=str(exc),
        )
