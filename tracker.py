"""
tracker.py
Handles adding, completing, listing, and deleting tasks/assignments.
Data is stored locally in data/tasks.json.
"""

import json
import os
from datetime import datetime, date

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "tasks.json")


def _load() -> list:
    """Load tasks from disk."""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def _save(tasks: list) -> None:
    """Save tasks to disk."""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def add_task(subject: str, description: str, deadline: str, priority: str = "medium") -> dict:
    """
    Add a new task.

    Args:
        subject:     The class/subject (e.g. 'AP Chemistry')
        description: What needs to be done (e.g. 'Chapter 5 worksheet')
        deadline:    Due date as YYYY-MM-DD string
        priority:    'low', 'medium', or 'high'

    Returns:
        The newly created task dict.
    """
    tasks = _load()

    task = {
        "id": len(tasks) + 1,
        "subject": subject,
        "description": description,
        "deadline": deadline,
        "priority": priority.lower(),
        "completed": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    tasks.append(task)
    _save(tasks)
    return task


def complete_task(task_id: int) -> bool:
    """Mark a task as completed. Returns True if found, False otherwise."""
    tasks = _load()
    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = True
            task["completed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            _save(tasks)
            return True
    return False


def delete_task(task_id: int) -> bool:
    """Delete a task by ID. Returns True if found, False otherwise."""
    tasks = _load()
    original_len = len(tasks)
    tasks = [t for t in tasks if t["id"] != task_id]
    if len(tasks) < original_len:
        _save(tasks)
        return True
    return False


def get_all_tasks(show_completed: bool = False) -> list:
    """Return tasks, optionally including completed ones."""
    tasks = _load()
    if not show_completed:
        tasks = [t for t in tasks if not t["completed"]]
    return tasks


def get_upcoming(days: int = 7) -> list:
    """Return incomplete tasks due within the next `days` days, sorted by deadline."""
    tasks = _load()
    today = date.today()
    upcoming = []

    for task in tasks:
        if task["completed"]:
            continue
        try:
            due = datetime.strptime(task["deadline"], "%Y-%m-%d").date()
            delta = (due - today).days
            if 0 <= delta <= days:
                task["days_left"] = delta
                upcoming.append(task)
        except ValueError:
            pass

    return sorted(upcoming, key=lambda t: t["deadline"])


def get_overdue() -> list:
    """Return incomplete tasks whose deadline has already passed."""
    tasks = _load()
    today = date.today()
    overdue = []

    for task in tasks:
        if task["completed"]:
            continue
        try:
            due = datetime.strptime(task["deadline"], "%Y-%m-%d").date()
            if due < today:
                overdue.append(task)
        except ValueError:
            pass

    return sorted(overdue, key=lambda t: t["deadline"])
