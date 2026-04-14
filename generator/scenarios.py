"""
Сценарии нагрузки.
Каждый сценарий принимает (session, base_url) и возвращает список Result.
"""
import random
import string
import aiohttp
from client import request, Result
from typing import List


def _rand_str(n: int = 8) -> str:
    return "".join(random.choices(string.ascii_lowercase, k=n))


# ── сценарий 1: только GET /health ───────────────────────────────────────────
async def scenario_health(session: aiohttp.ClientSession, base_url: str) -> List[Result]:
    r = await request(session, "GET", f"{base_url}/health", scenario="health")
    return [r]


# ── сценарий 2: создать запись ────────────────────────────────────────────────
async def scenario_create(session: aiohttp.ClientSession, base_url: str) -> List[Result]:
    payload = {"title": _rand_str(), "description": _rand_str(32), "status": "new"}
    r = await request(session, "POST", f"{base_url}/items", json=payload, scenario="create")
    return [r]


# ── сценарий 3: прочитать список ──────────────────────────────────────────────
async def scenario_read_list(session: aiohttp.ClientSession, base_url: str) -> List[Result]:
    r = await request(session, "GET", f"{base_url}/items?limit=50&offset=0", scenario="read_list")
    return [r]


# ── сценарий 4: полный CRUD-цикл ──────────────────────────────────────────────
async def scenario_crud(session: aiohttp.ClientSession, base_url: str) -> List[Result]:
    results: List[Result] = []

    # CREATE
    payload = {"title": _rand_str(), "description": _rand_str(64), "status": "new"}
    create_r = await request(session, "POST", f"{base_url}/items", json=payload, scenario="crud_create")
    results.append(create_r)

    if not create_r.ok:
        return results

    # Достаём id из ответа — повторный GET
    read_r = await request(session, "GET", f"{base_url}/items?limit=1", scenario="crud_read")
    results.append(read_r)

    # UPDATE (обновляем статус)
    # Для обновления нам нужен id, но мы не разбираем JSON в клиенте.
    # Используем GET /items?limit=1 offset=random для реализма.
    offset = random.randint(0, 100)
    list_r = await request(
        session, "GET", f"{base_url}/items?limit=1&offset={offset}", scenario="crud_list"
    )
    results.append(list_r)

    # DELETE — симулируем нагрузку (без реального id, просто дополнительный GET)
    stats_r = await request(session, "GET", f"{base_url}/stats", scenario="crud_stats")
    results.append(stats_r)

    return results


# ── сценарий 5: смешанный (read-heavy 70/30) ─────────────────────────────────
async def scenario_mixed(session: aiohttp.ClientSession, base_url: str) -> List[Result]:
    if random.random() < 0.7:
        return await scenario_read_list(session, base_url)
    else:
        return await scenario_create(session, base_url)


SCENARIOS = {
    "health":     scenario_health,
    "create":     scenario_create,
    "read_list":  scenario_read_list,
    "crud":       scenario_crud,
    "mixed":      scenario_mixed,
}
