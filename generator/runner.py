"""
Основной запускатор генератора трафика.

Использование:
    python runner.py --profile constant --scenario mixed --concurrency 50 --duration 60
    python runner.py --profile ramp --scenario crud --start-users 5 --end-users 100
    python runner.py --profile spike --scenario create
    python runner.py --profile soak --scenario read_list --duration-min 10
"""
import asyncio
import argparse
import time
import os
import json

from config import Config
from scenarios import SCENARIOS
from profiles.constant import run as run_constant
from profiles.ramp import run as run_ramp
from profiles.spike import run as run_spike
from profiles.soak import run as run_soak
from stats import summarize
from reports.csv_report import save as save_csv
from reports.json_report import save as save_json


def parse_args() -> Config:
    parser = argparse.ArgumentParser(description="Traffic Generator for IS Performance Evaluation")
    parser.add_argument("--base-url",       default="http://192.168.122.10")
    parser.add_argument("--scenario",       default="mixed",
                        choices=["health", "create", "read_list", "crud", "mixed"])
    parser.add_argument("--profile",        default="constant",
                        choices=["constant", "ramp", "spike", "soak"])
    parser.add_argument("--concurrency",    type=int, default=50)
    parser.add_argument("--duration",       type=int, default=60,  help="Секунды (constant/spike)")
    parser.add_argument("--start-users",    type=int, default=5)
    parser.add_argument("--end-users",      type=int, default=100)
    parser.add_argument("--ramp-duration",  type=int, default=60)
    parser.add_argument("--hold-duration",  type=int, default=30)
    parser.add_argument("--base-users",     type=int, default=20)
    parser.add_argument("--spike-users",    type=int, default=200)
    parser.add_argument("--base-dur",       type=int, default=30)
    parser.add_argument("--spike-dur",      type=int, default=15)
    parser.add_argument("--recovery-dur",   type=int, default=30)
    parser.add_argument("--duration-min",   type=int, default=10)
    parser.add_argument("--out-dir",        default="results")

    args = parser.parse_args()
    cfg = Config()
    cfg.base_url            = args.base_url
    cfg.scenario            = args.scenario
    cfg.profile             = args.profile
    cfg.concurrency         = args.concurrency
    cfg.duration_sec        = args.duration
    cfg.start_users         = args.start_users
    cfg.end_users           = args.end_users
    cfg.ramp_duration_sec   = args.ramp_duration
    cfg.hold_duration_sec   = args.hold_duration
    cfg.base_users          = args.base_users
    cfg.spike_users         = args.spike_users
    cfg.base_duration_sec   = args.base_dur
    cfg.spike_duration_sec  = args.spike_dur
    cfg.recovery_duration_sec = args.recovery_dur
    cfg.duration_min        = args.duration_min
    cfg.out_dir             = args.out_dir
    return cfg


async def main():
    cfg = parse_args()
    scenario_fn = SCENARIOS[cfg.scenario]

    print(f"[generator] profile={cfg.profile}  scenario={cfg.scenario}  url={cfg.base_url}")

    t_start = time.perf_counter()

    if cfg.profile == "constant":
        results = await run_constant(cfg.base_url, scenario_fn, cfg.duration_sec, cfg.concurrency)

    elif cfg.profile == "ramp":
        results = await run_ramp(
            cfg.base_url, scenario_fn,
            cfg.start_users, cfg.end_users,
            cfg.ramp_duration_sec, cfg.hold_duration_sec,
        )

    elif cfg.profile == "spike":
        results = await run_spike(
            cfg.base_url, scenario_fn,
            cfg.base_users, cfg.spike_users,
            cfg.base_duration_sec, cfg.spike_duration_sec,
            cfg.recovery_duration_sec,
        )

    elif cfg.profile == "soak":
        results = await run_soak(cfg.base_url, scenario_fn, cfg.duration_min, cfg.concurrency)

    else:
        raise ValueError(f"Unknown profile: {cfg.profile}")

    total_time = time.perf_counter() - t_start
    summary = summarize(results, total_time)

    # Вывод в консоль
    print("\n══ РЕЗУЛЬТАТЫ ════════════════════════════════")
    print(f"  Запросов всего:   {summary['total_requests']}")
    print(f"  Успешных:         {summary['successful']}")
    print(f"  Ошибок:           {summary['errors']}  ({summary['error_rate']*100:.1f}%)")
    print(f"  RPS:              {summary['rps']}")
    print(f"  Avg latency:      {summary['avg_latency_ms']} ms")
    print(f"  P50:              {summary['p50_ms']} ms")
    print(f"  P95:              {summary['p95_ms']} ms")
    print(f"  P99:              {summary['p99_ms']} ms")
    print(f"  Трафик получен:   {summary['throughput_kb']} KB")
    print("══════════════════════════════════════════════\n")

    # Сохранение отчётов
    tag = f"{cfg.profile}_{cfg.scenario}"
    os.makedirs(cfg.out_dir, exist_ok=True)
    csv_path  = os.path.join(cfg.out_dir, f"{tag}_raw.csv")
    json_path = os.path.join(cfg.out_dir, f"{tag}_summary.json")

    save_csv(results, csv_path)
    save_json(summary, json_path)
    print(f"[generator] CSV  → {csv_path}")
    print(f"[generator] JSON → {json_path}")


if __name__ == "__main__":
    asyncio.run(main())
