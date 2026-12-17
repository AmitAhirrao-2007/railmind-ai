"""Generate synthetic Indian winter corridor demo data for RailMind AI.

Outputs:
    - data/trains.json
    - data/maintenance_tasks.json

All generated records are strictly synthetic demo data and are not affiliated
with live Indian Railways feeds.
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SYNTHETIC_DISCLAIMER = (
    "SYNTHETIC DEMO DATA ONLY — Generated for RailMind AI (AWS Winter Hacks 2026). "
    "Not affiliated with Indian Railways live feeds."
)

SEED = 2026


def build_trains_dataset(rng: random.Random, base_time: datetime) -> dict:
    """Build synthetic winter fog corridor train schedules and telemetry."""
    corridor_trains = [
        ("12302", "Howrah Rajdhani Express", "NDLS", "HWH", "Rajdhani", "CNB", 1),
        ("12004", "Lucknow Swarna Shatabdi", "NDLS", "LKO", "Shatabdi", "ALJN", 1),
        ("12418", "Prayagraj Express", "NDLS", "PRYJ", "Superfast", "TDL", 2),
        ("12560", "Shiv Ganga Express", "NDLS", "BSBS", "Superfast", "PRYJ", 2),
        ("12394", "Sampoorna Kranti Express", "NDLS", "RJPB", "Superfast", "DDU", 2),
        ("12420", "Gomti Express", "NDLS", "LKO", "Superfast", "GZB", 3),
        ("12802", "Purushottam Express", "NDLS", "PURI", "Superfast", "CNB", 2),
        ("12274", "Howrah Duronto Express", "NDLS", "HWH", "Duronto", "PRYJ", 1),
        ("15013", "Ranikhet Express", "JSM", "KGM", "Mail/Express", "MB", 3),
        ("14218", "Unchahar Express", "CDG", "PYGS", "Mail/Express", "CNB", 4),
    ]

    fog_zones = {
        "GZB": (0.55, 0.85),
        "ALJN": (0.65, 0.92),
        "TDL": (0.70, 0.96),
        "CNB": (0.60, 0.95),
        "PRYJ": (0.45, 0.80),
        "DDU": (0.40, 0.78),
        "MB": (0.50, 0.85),
    }

    trains = []
    for idx, (train_id, name, origin, dest, category, section, priority) in enumerate(
        corridor_trains
    ):
        fog_min, fog_max = fog_zones.get(section, (0.35, 0.75))
        fog_severity = round(rng.uniform(fog_min, fog_max), 2)
        visibility_m = int(round(max(30, (1.0 - fog_severity) * 900)))
        scheduled_arrival = base_time + timedelta(hours=idx * 1.25 + 2)
        baseline_delay = int(
            round(fog_severity * rng.uniform(75, 165) + (priority - 1) * 12)
        )

        trains.append(
            {
                "train_id": train_id,
                "train_name": name,
                "category": category,
                "priority_tier": priority,
                "origin": origin,
                "destination": dest,
                "current_section": section,
                "corridor": "Northern Winter Fog Corridor (NDLS-CNB-PRYJ-DDU)",
                "scheduled_arrival_utc": scheduled_arrival.isoformat(),
                "fog_severity": fog_severity,
                "visibility_meters": visibility_m,
                "ambient_temp_c": round(rng.uniform(4.0, 11.5), 1),
                "speed_restriction_kmph": 60 if fog_severity >= 0.75 else (75 if fog_severity >= 0.5 else 110),
                "observed_delay_minutes": baseline_delay,
                "is_synthetic_demo": True,
            }
        )

    return {
        "dataset": "railmind_synthetic_trains",
        "is_synthetic_demo": True,
        "disclaimer": SYNTHETIC_DISCLAIMER,
        "generated_at_utc": base_time.isoformat(),
        "corridor": "NDLS-CNB-PRYJ-DDU",
        "record_count": len(trains),
        "trains": trains,
    }


def build_maintenance_tasks_dataset(rng: random.Random, base_time: datetime) -> dict:
    """Build synthetic winter corridor maintenance block tasks for CP-SAT scheduling."""
    task_templates = [
        ("MT-101", "GZB-ALJN", "Track ultrasonic flaw detection (winter rail fracture check)", 90, 5, True),
        ("MT-102", "ALJN-TDL", "OHE catenary tension & insulator inspection", 75, 4, False),
        ("MT-103", "TDL-CNB", "Fog signal & point-machine heater calibration", 120, 5, True),
        ("MT-104", "CNB-PRYJ", "Ballast tamping & sleeper fastening check", 150, 3, True),
        ("MT-105", "PRYJ-DDU", "Turnout switch replacement & interlocking test", 110, 4, True),
        ("MT-106", "GZB-MB", "Cold-weather rail joint weld inspection", 60, 3, False),
        ("MT-107", "CNB-LKO", "Automated block signalling relay check", 80, 4, False),
        ("MT-108", "ALJN-CNB", "Level crossing boom & fog warning beacon service", 45, 2, False),
    ]

    tasks = []
    for idx, (task_id, section, title, duration_min, priority, requires_power_block) in enumerate(
        task_templates
    ):
        earliest_start = base_time + timedelta(hours=rng.randint(0, 4))
        latest_finish = earliest_start + timedelta(hours=rng.randint(8, 16))
        tasks.append(
            {
                "task_id": task_id,
                "corridor_section": section,
                "title": title,
                "duration_minutes": duration_min,
                "priority": priority,
                "requires_ohe_power_block": requires_power_block,
                "crew_size": rng.randint(6, 18),
                "earliest_start_utc": earliest_start.isoformat(),
                "latest_finish_utc": latest_finish.isoformat(),
                "max_allowed_fog_severity": round(rng.uniform(0.55, 0.85), 2),
                "equipment_required": "Track Recording Car" if idx % 2 == 0 else "Tower Wagon",
                "is_synthetic_demo": True,
            }
        )

    return {
        "dataset": "railmind_synthetic_maintenance_tasks",
        "is_synthetic_demo": True,
        "disclaimer": SYNTHETIC_DISCLAIMER,
        "generated_at_utc": base_time.isoformat(),
        "corridor": "NDLS-CNB-PRYJ-DDU",
        "record_count": len(tasks),
        "maintenance_tasks": tasks,
    }


def main() -> None:
    """Generate synthetic JSON datasets into the data/ directory."""
    rng = random.Random(SEED)
    base_time = datetime(2026, 12, 17, 16, 0, 0, tzinfo=timezone.utc)

    data_dir = Path(__file__).resolve().parent
    trains_path = data_dir / "trains.json"
    tasks_path = data_dir / "maintenance_tasks.json"

    trains_payload = build_trains_dataset(rng, base_time)
    tasks_payload = build_maintenance_tasks_dataset(rng, base_time)

    trains_path.write_text(json.dumps(trains_payload, indent=2) + "\n", encoding="utf-8")
    tasks_path.write_text(json.dumps(tasks_payload, indent=2) + "\n", encoding="utf-8")

    print(f"Generated {trains_payload['record_count']} synthetic train records -> {trains_path}")
    print(
        f"Generated {tasks_payload['record_count']} synthetic maintenance tasks -> {tasks_path}"
    )


if __name__ == "__main__":
    main()
