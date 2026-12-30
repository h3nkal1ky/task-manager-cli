from __future__ import annotations

import json
from pathlib import Path

from tasks import Task

TASKS_PATH = Path("tasks.json")


def load_tasks() -> list[Task]:
    """Return an empty list if the file is missing. Propagate other errors."""
    try:
        with TASKS_PATH.open("r", encoding="utf-8") as file:
            tasks: list[Task] = json.load(file)
            return tasks
    except FileNotFoundError:
        return []


def save_tasks(tasks: list[Task]) -> None:
    with TASKS_PATH.open("w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=4)
