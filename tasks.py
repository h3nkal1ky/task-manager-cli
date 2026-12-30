from __future__ import annotations

from typing import TypedDict


class Task(TypedDict):
    id: int
    title: str
    completed: bool


def _validate_title(title: str) -> None:
    """Reject blank titles while preserving whitespace in valid titles."""
    if not title.strip():
        raise ValueError("Empty task title")


def _find_task(tasks: list[Task], task_id: int) -> Task:
    """Return the first matching task or raise LookupError."""
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise LookupError(task_id)


def add_task(tasks: list[Task], title: str) -> None:
    _validate_title(title)
    next_id = max((task["id"] for task in tasks), default=0) + 1
    tasks.append({"id": next_id, "title": title, "completed": False})


def complete_task(tasks: list[Task], task_id: int) -> None:
    task = _find_task(tasks, task_id)
    task["completed"] = True


def edit_task(tasks: list[Task], task_id: int, title: str) -> None:
    _validate_title(title)
    task = _find_task(tasks, task_id)
    task["title"] = title


def delete_task(tasks: list[Task], task_id: int) -> None:
    tasks.remove(_find_task(tasks, task_id))
