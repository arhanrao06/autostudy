# AutoStudy — Smart Study Planner & Task Automator

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

A command-line automation tool for high school students to manage assignments, track deadlines, and automatically generate personalized weekly study schedules — no calendar app required.

---

## Features

- **Task Tracker** — add assignments with subject, description, deadline, and priority (low / medium / high)
- **Deadline Alerts** — instantly see what's due in the next 7 days or what's already overdue
- **Auto-Scheduler** — enter your subjects and weekly hours; the planner spreads sessions across the week automatically
- **Persistent Storage** — all data is saved locally as JSON, no database or internet connection needed
- **Color-coded CLI** — clean, readable terminal output powered by `colorama`

---

## Demo

```
  ╔══════════════════════════════════╗
  ║     AutoStudy — Study Planner    ║
  ╚══════════════════════════════════╝

  1.  View pending tasks
  2.  View upcoming deadlines (7 days)
  3.  View overdue tasks
  4.  Add a new task
  5.  Mark a task as complete
  6.  Delete a task
  7.  Generate a weekly study schedule
  8.  View saved study schedule
  0.  Quit
```

**Generated schedule example:**

```
  Weekly Study Schedule (generated 2024-09-15 10:30)
  Daily study goal: 3.0 hours

  Monday      AP Chemistry (60 min),  AP Calculus (30 min)
  Tuesday     AP English (60 min),  AP History (30 min)
  Wednesday   AP Chemistry (60 min),  AP Calculus (30 min)
  Thursday    AP English (30 min),  AP History (60 min)
  Friday      AP Chemistry (30 min),  AP Calculus (30 min)
  Saturday    [ Rest day ]
  Sunday      AP English (30 min)
```

---

## Getting Started

### Prerequisites

- Python 3.10 or higher

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/autostudy.git
cd autostudy

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python main.py
```

---

## Project Structure

```
autostudy/
├── main.py          # CLI entry point and menu
├── tracker.py       # Task management (add, complete, delete, query)
├── planner.py       # Weekly schedule generation
├── data/            # Auto-created; stores tasks.json and schedule.json
├── requirements.txt
├── .gitignore
└── README.md
```

---

## How It Works

### Task Tracker (`tracker.py`)
Tasks are stored in `data/tasks.json`. Each task has:
- Subject, description, deadline, priority
- `completed` flag toggled by the user
- Timestamps for creation and completion

### Schedule Planner (`planner.py`)
1. Takes a list of subjects and their desired weekly hours
2. Converts hours into 30-minute study blocks
3. Distributes blocks evenly across the week, respecting your daily hour limit
4. Saves the result to `data/schedule.json` for later viewing

---

## Technologies Used

- **Python 3** — core language
- **JSON** — lightweight local data storage
- **colorama** — cross-platform terminal colors
- **datetime** — deadline tracking and schedule generation

---

## Future Improvements

- Email/SMS reminders via `smtplib` or Twilio
- Export schedule to Google Calendar
- GPA tracker per subject
- Pomodoro timer integration

---

## License

MIT License — free to use, modify, and distribute.
