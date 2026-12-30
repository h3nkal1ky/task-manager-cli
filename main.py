from __future__ import annotations

import argparse
import json

from storage import load_tasks, save_tasks
from tasks import Task, add_task, complete_task, delete_task, edit_task


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Управление списком задач")
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="Добавление задачи")
    add_parser.add_argument("task_name")

    list_parser = commands.add_parser("list", help="Просмотр списка задач")
    list_parser.add_argument(
        "--status",
        choices=("completed", "pending"),
        help="Показать только выполненные (completed) или невыполненные (pending) задачи",
    )

    done_parser = commands.add_parser("done", help="Отметка задачи как выполненной")
    done_parser.add_argument("task_id", type=int)

    edit_parser = commands.add_parser("edit", help="Изменение названия задачи")
    edit_parser.add_argument("task_id", type=int)
    edit_parser.add_argument("task_name")

    delete_parser = commands.add_parser("delete", help="Удаление задачи")
    delete_parser.add_argument("task_id", type=int)

    return parser.parse_args()


def print_tasks(tasks: list[Task]) -> None:
    if not tasks:
        print("Список задач пуст")
        return

    for task in tasks:
        status = "Completed" if task["completed"] else "Pending"
        print(f"{task['id']} {task['title']} {status}")


def apply_change(args: argparse.Namespace, tasks: list[Task]) -> None:
    if args.command == "add":
        add_task(tasks, args.task_name)
    elif args.command == "done":
        complete_task(tasks, args.task_id)
    elif args.command == "edit":
        edit_task(tasks, args.task_id, args.task_name)
    elif args.command == "delete":
        delete_task(tasks, args.task_id)


def main() -> int:
    args = parse_args()
    try:
        tasks = load_tasks()
    except json.JSONDecodeError:
        print("Файл tasks.json повреждён")
        return 1
    except OSError:
        print("Не удалось прочитать файл tasks.json")
        return 1

    if args.command == "list":
        if args.status is not None:
            completed = args.status == "completed"
            tasks = [task for task in tasks if task["completed"] == completed]
        print_tasks(tasks)
        return 0

    try:
        apply_change(args, tasks)
    except ValueError:
        print("Название задачи не может быть пустым")
        return 1
    except LookupError:
        print("Задача не найдена")
        return 1

    try:
        save_tasks(tasks)
    except OSError:
        print("Не удалось записать файл tasks.json")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
