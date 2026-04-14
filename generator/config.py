"""
Конфигурация теста. Можно задать через Python-импорт или переопределить из CLI.
"""
from dataclasses import dataclass, field
from typing import Literal, Optional


@dataclass
class Config:
    # Адрес тестируемой ИС
    base_url: str = "http://192.168.122.10"

    # Сценарий: health | create | read_list | crud | mixed
    scenario: str = "mixed"

    # Профиль нагрузки: constant | ramp | spike | soak
    profile: str = "constant"

    # --- constant / soak ---
    duration_sec: int = 60
    concurrency: int = 50

    # --- ramp ---
    start_users: int = 5
    end_users: int = 100
    ramp_duration_sec: int = 60
    hold_duration_sec: int = 30

    # --- spike ---
    base_users: int = 20
    spike_users: int = 200
    base_duration_sec: int = 30
    spike_duration_sec: int = 15
    recovery_duration_sec: int = 30

    # --- soak ---
    duration_min: int = 10

    # Куда сохранять результаты
    out_dir: str = "results"
