"""
Сохранение сводного JSON-отчёта.
"""
import json
import os
from typing import Dict, Any


def save(summary: Dict[str, Any], path: str) -> str:
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    return path
