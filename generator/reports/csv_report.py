"""
Экспорт сырых результатов в CSV для дальнейшего анализа / построения графиков.
"""
import csv
import os
from typing import List
from client import Result


def save(results: List[Result], path: str) -> str:
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    fields = ["ts", "scenario", "method", "path", "status", "ok", "latency_ms", "bytes_recv", "error"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for r in results:
            writer.writerow({
                "ts":          round(r.ts, 3),
                "scenario":    r.scenario,
                "method":      r.method,
                "path":        r.path,
                "status":      r.status,
                "ok":          int(r.ok),
                "latency_ms":  round(r.latency * 1000, 2),
                "bytes_recv":  r.bytes_recv,
                "error":       r.error or "",
            })
    return path
