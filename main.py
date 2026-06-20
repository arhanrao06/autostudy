"""
AutoStudy - Smart Study Planner & Task Automator
=================================================
A command-line tool for high school students to organize assignments,
track deadlines, and auto-generate weekly study schedules.

Usage:
    python main.py
"""

import sys
from datetime import datetime

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLOR = True
except ImportError:
    COLOR = False

import tracker
import planner


# ── Colour helpers ────────────────────────────────────────────────────────────

def c(text: str, color: str) -> str:
    """Wrap text in a colorama color if available."""
    if not COLOR:
        return text
    colors = {
        "green":  Fore.GREEN,
        "red":    Fore.RED,
        "yellow": Fore.YELLOW,
        "cyan":   Fore.CYAN,
        "blue":   Fore.BLUE,
        "bold":   Style.BRIGHT,
        "dim":    Style.DIM,
    }
    return colors.get(color, "") + text + Style.RESET_ALL


def header(title: str) -> None:
    print("\n" + c("─" * 50, "cyan"))
    print(c(f"  {title}", "bold"))
    print(c("─" * 50, "cyan"))


# ── Task display ──────────────────────────────────────────────────────────────

PRIORITY_COLOR = {"high": "red", "medium": "yellow", "low": "green"}


def print_task(task: dict, show_id: bool = True) -> None:
    pid   = f"[#{task['id']}]" if show_id else ""
    pri   = task.get("priority", "medium")
    badge = c(f"[{pri.upper()}]", PRIORITY_COLOR.get(pri, "cyan"))
    done  = c("[DONE]", "green") if task["completed"] else ""
    print(f"  {pid} {badge} {task['subject']} — {task['description']}")
    print(c(f"       Due: {task['deadline']}  {done}", "dim"))


# ── Menu actions ──────────────────────────────────────────────────────────────

def menu_add_task() -> None:
    header("Add New Task")
    subject     = input("  Subject (e.g. AP Chemistry): ").strip()
    description = input("  Description (e.g. Chapter 5 worksheet): ").strip()

    # Deadline with validation
    while True:
        deadline = input("  Deadline (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(deadline, "%Y-%m-%d")
            break
        except ValueError:
            print(c("  Invalid date format. Try again.", "red"))

    priority = input("  Priority [low / medium / high] (default: medium): ").strip().lower()
    if priority not in ("low", "medium", "high"):
        priority = "medium"

    task = tracker.add_task(subject, description, deadline, priority)
    print(c(f"\n  Task #{task['id']} added successfully!", "green"))


def menu_view_tasks() -> None:
    header("All Pending Tasks")
    tasks = tracker.get_all_tasks(show_completed=False)
    if not tasks:
        print(c("  No pending tasks. You're all caught up!", "green"))
        return
    for task in tasks:
        print_task(task)
        print()


def menu_upcoming() -> None:
    header("Upcoming Deadlines (next 7 days)")
    tasks = tracker.get_upcoming(days=7)
    if not tasks:
        print(c("  Nothing due in the next 7 days.", "green"))
        return
    for task in tasks:
        days_left = task.get("days_left", 0)
        label = c("TODAY!", "red") if days_left == 0 else c(f"{days_left} day(s) left", "yellow")
        print_task(task)
        print(c(f"       {label}", "bold"))
        print()


def menu_overdue() -> None:
    header("Overdue Tasks")
    tasks = tracker.get_overdue()
    if not tasks:
        print(c("  No overdue tasks.", "green"))
        return
    for task in tasks:
        print_task(task)
    print()


def menu_complete_task() -> None:
    header("Complete a Task")
    tasks = tracker.get_all_tasks(show_completed=False)
    if not tasks:
        print(c("  No pending tasks.", "green"))
        return
    for task in tasks:
        print_task(task)
    print()
    try:
        tid = int(input("  Enter task ID to mark complete: ").strip())
    except ValueError:
        print(c("  Invalid ID.", "red"))
        return
    if tracker.complete_task(tid):
        print(c(f"\n  Task #{tid} marked as complete!", "green"))
    else:
        print(c(f"\n  Task #{tid} not found.", "red"))


def menu_delete_task() -> None:
    header("Delete a Task")
    tasks = tracker.get_all_tasks(show_completed=True)
    if not tasks:
        print(c("  No tasks to delete.", "green"))
        return
    for task in tasks:
        print_task(task)
    print()
    try:
        tid = int(input("  Enter task ID to delete: ").strip())
    except ValueError:
        print(c("  Invalid ID.", "red"))
        return
    if tracker.delete_task(tid):
        print(c(f"\n  Task #{tid} deleted.", "yellow"))
    else:
        print(c(f"\n  Task #{tid} not found.", "red"))


def menu_generate_schedule() -> None:
    header("Generate Weekly Study Schedule")
    print("  Enter your subjects and how many hours/week you want to study each.")
    print(c("  Type 'done' when finished.\n", "dim"))

    subjects = []
    while True:
        name = input("  Subject name (or 'done'): ").strip()
        if name.lower() == "done":
            break
        if not name:
            continue
        while True:
            try:
                hours = float(input(f"  Hours/week for {name}: ").strip())
                if hours <= 0:
                    raise ValueError
                break
            except ValueError:
                print(c("  Please enter a positive number.", "red"))
        subjects.append({"name": name, "hours_per_week": hours})

    if not subjects:
        print(c("  No subjects entered.", "yellow"))
        return

    while True:
        try:
            daily = float(input("\n  How many hours can you study per day? ").strip())
            if daily <= 0:
                raise ValueError
            break
        except ValueError:
            print(c("  Please enter a positive number.", "red"))

    data = planner.generate_schedule(subjects, daily_hours=daily)
    print(planner.format_schedule(data))
    print(c("\n  Schedule saved to data/schedule.json", "green"))


def menu_view_schedule() -> None:
    header("My Weekly Study Schedule")
    data = planner.load_schedule()
    if not data:
        print(c("  No schedule found. Generate one first (option 6).", "yellow"))
        return
    print(planner.format_schedule(data))

    # Show today's plan
    today_blocks = planner.get_todays_plan(data)
    if today_blocks:
        print(c("\n  Today's focus:", "bold"))
        grouped: dict[str, int] = {}
        for b in today_blocks:
            grouped[b["subject"]] = grouped.get(b["subject"], 0) + b["duration_min"]
        for subj, mins in grouped.items():
            print(f"    • {subj}: {mins} min")


# ── Main loop ─────────────────────────────────────────────────────────────────

MENU = [
    ("View pending tasks",              menu_view_tasks),
    ("View upcoming deadlines (7 days)",menu_upcoming),
    ("View overdue tasks",              menu_overdue),
    ("Add a new task",                  menu_add_task),
    ("Mark a task as complete",         menu_complete_task),
    ("Delete a task",                   menu_delete_task),
    ("Generate a weekly study schedule",menu_generate_schedule),
    ("View saved study schedule",       menu_view_schedule),
]


def main() -> None:
    print(c("\n  ╔══════════════════════════════════╗", "cyan"))
    print(c("  ║     AutoStudy — Study Planner    ║", "cyan"))
    print(c("  ╚══════════════════════════════════╝", "cyan"))

    while True:
        print()
        for i, (label, _) in enumerate(MENU, start=1):
            print(f"  {c(str(i), 'yellow')}.  {label}")
        print(f"  {c('0', 'yellow')}.  Quit\n")

        choice = input("  Choose an option: ").strip()

        if choice == "0":
            print(c("\n  Goodbye! Keep studying! 📚\n", "green"))
            sys.exit(0)

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(MENU):
                MENU[idx][1]()
            else:
                print(c("  Invalid option. Choose 0–8.", "red"))
        except ValueError:
            print(c("  Please enter a number.", "red"))


if __name__ == "__main__":
    main()
