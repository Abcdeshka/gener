"""
Расчёт агрегированных метрик по списку Result.
"""
import math
from typing import List, Dict, Any
from client import Result


def percentile(values: List[float], p: float) -> float:
    if not values:
        return 0.0
    sv = sorted(values)
    idx = (len(sv) - 1) * p / 100
    lo, hi = int(idx), min(int(idx) + 1, len(sv) - 1)
    return sv[lo] + (sv[hi] - sv[lo]) * (idx - lo)


def summarize(results: List[Result], total_time_sec: float) -> Dict[str, Any]:
    if not results:
        return {}

    latencies = [r.latency for r in results]
    errors = [r for r in results if not r.ok]
    ok_count = len(results) - len(errors)

    by_scenario: Dict[str, List[Result]] = {}
    for r in results:
        by_scenario.setdefault(r.scenario, []).append(r)

    scenario_stats = {}
    for sc, rs in by_scenario.items():
        lats = [r.latency for r in rs]
        errs = [r for r in rs if not r.ok]
        scenario_stats[sc] = {
            "requests":   len(rs),
            "errors":     len(errs),
            "avg_ms":     round(sum(lats) / len(lats) * 1000, 2),
            "p50_ms":     round(percentile(lats, 50) * 1000, 2),
            "p95_ms":     round(percentile(lats, 95) * 1000, 2),
            "p99_ms":     round(percentile(lats, 99) * 1000, 2),
            "error_rate": round(len(errs) / len(rs), 4),
        }

    return {
        "total_requests": len(results),
        "successful":     ok_count,
        "errors":         len(errors),
        "error_rate":     round(len(errors) / len(results), 4),
        "duration_sec":   round(total_time_sec, 2),
        "rps":            round(len(results) / total_time_sec, 2) if total_time_sec else 0,
        "avg_latency_ms": round(sum(latencies) / len(latencies) * 1000, 2),
        "min_latency_ms": round(min(latencies) * 1000, 2),
        "max_latency_ms": round(max(latencies) * 1000, 2),
        "p50_ms":         round(percentile(latencies, 50) * 1000, 2),
        "p95_ms":         round(percentile(latencies, 95) * 1000, 2),
        "p99_ms":         round(percentile(latencies, 99) * 1000, 2),
        "throughput_kb":  round(sum(r.bytes_recv for r in results) / 1024, 2),
        "by_scenario":    scenario_stats,
    }
