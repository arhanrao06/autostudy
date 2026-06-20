"""
planner.py
Automatically generates a weekly study schedule based on subjects,
their required weekly hours, and daily study availability.
"""

import json
import os
from datetime import datetime, timedelta, date

SCHEDULE_FILE = os.path.join(os.path.dirname(__file__), "data", "schedule.json")

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def generate_schedule(subjects: list[dict], daily_hours: float = 3.0) -> dict:
    """
    Generate a weekly study schedule.

    Args:
        subjects: List of dicts with keys 'name' and 'hours_per_week'.
                  Example: [{"name": "Math", "hours_per_week": 4}, ...]
        daily_hours: Max study hours available per day.

    Returns:
        A dict mapping each day to a list of study blocks.
    """
    # Validate and normalize subjects
    total_requested = sum(s["hours_per_week"] for s in subjects)
    total_available = daily_hours * 7

    # Scale down if the user asked for more than is available
    if total_requested > total_available:
        scale = total_available / total_requested
        subjects = [
            {**s, "hours_per_week": round(s["hours_per_week"] * scale, 2)}
            for s in subjects
        ]

    # Build a pool of (subject, minutes) blocks — 30-min increments
    pool = []
    for s in subjects:
        blocks_needed = round(s["hours_per_week"] * 2)  # each block = 30 min
        pool.extend([s["name"]] * blocks_needed)

    # Spread blocks evenly across the week
    schedule = {day: [] for day in DAYS}
    max_blocks_per_day = int(daily_hours * 2)

    day_index = 0
    for subject in pool:
        # Find the next day with room
        for _ in range(7):
            day = DAYS[day_index % 7]
            if len(schedule[day]) < max_blocks_per_day:
                schedule[day].append({"subject": subject, "duration_min": 30})
                day_index += 1
                break
            day_index += 1

    # Save to disk
    result = {
        "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "daily_hours": daily_hours,
        "subjects": [s["name"] for s in subjects],
        "schedule": schedule,
    }

    os.makedirs(os.path.dirname(SCHEDULE_FILE), exist_ok=True)
    with open(SCHEDULE_FILE, "w") as f:
        json.dump(result, f, indent=2)

    return result


def load_schedule() -> dict | None:
    """Load the most recently saved schedule from disk."""
    if not os.path.exists(SCHEDULE_FILE):
        return None
    with open(SCHEDULE_FILE, "r") as f:
        return json.load(f)


def format_schedule(schedule_data: dict) -> str:
    """Return a pretty-printed string version of the schedule."""
    lines = []
    lines.append(f"\n  Weekly Study Schedule (generated {schedule_data['generated_on']})")
    lines.append(f"  Daily study goal: {schedule_data['daily_hours']} hours\n")

    for day, blocks in schedule_data["schedule"].items():
        if not blocks:
            lines.append(f"  {day:10s}  [ Rest day ]")
            continue

        # Group consecutive same-subject blocks
        grouped = []
        for block in blocks:
            if grouped and grouped[-1][0] == block["subject"]:
                grouped[-1][1] += block["duration_min"]
            else:
                grouped.append([block["subject"], block["duration_min"]])

        summary = ",  ".join(f"{s} ({m} min)" for s, m in grouped)
        lines.append(f"  {day:10s}  {summary}")

    return "\n".join(lines)


def get_todays_plan(schedule_data: dict) -> list:
    """Return today's study blocks from the schedule."""
    today = date.today().strftime("%A")  # e.g. 'Monday'
    return schedule_data["schedule"].get(today, [])
