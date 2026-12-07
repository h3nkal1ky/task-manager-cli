# Task Manager CLI

import json
import argparse
from pathlib import Path


def save_tasks(tasks):
    path = Path("tasks.json")

    with path.open("w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=4)


def load_tasks():

    try:
        with Path("tasks.json").open("r", encoding="utf-8") as file:
            tasks = json.load(file)
            return tasks

    except FileNotFoundError:
        return []


def main() -> int:

    parser = argparse.ArgumentParser(description="Управление списком задач")
    commands = parser.add_subparsers(dest="command", required=True)

    add_parser = commands.add_parser("add", help="Добавление задачи")
    add_parser.add_argument("task_name")

    list_parser = commands.add_parser("list", help="Просмотр списка задач")

    done_parser = commands.add_parser("done", help="Отметка задачи как выполненной")
    done_parser.add_argument("task_id", type=int)

    edit_parser = commands.add_parser("edit", help="Изменение названия задачи")
    edit_parser.add_argument("task_id", type=int)
    edit_parser.add_argument("task_name")

    delete_parser = commands.add_parser("delete", help="Удаление задачи")
    delete_parser.add_argument("task_id", type=int)

    args = parser.parse_args()

    try:
        tasks = load_tasks()
    except json.JSONDecodeError:
        print("Файл tasks.json повреждён")
        return 1
    except OSError:
        print("Не удалось прочитать файл tasks.json")
        return 1
    else:
        if args.command == "add":
            if args.task_name.strip() == "":
                print("Название задачи не может быть пустым")
                return 1
            else:
                if not tasks:
                    new_id = 1
                else:
                    new_id = max(task["id"] for task in tasks) + 1

                cur_task = {"id": new_id, "title": args.task_name, "completed": False}
                tasks.append(cur_task)

                try:
                    save_tasks(tasks)
                except OSError:
                    print("Не удалось записать файл tasks.json")
                    return 1

        elif args.command == "list":
            if tasks:
                for task in tasks:
                    print(
                        f"{task['id']} {task['title']} {'Completed' if task['completed'] == True else 'Pending'}"
                    )
            else:
                print("Список задач пуст")

        elif args.command == "done":
            found = False

            for task in tasks:
                if task["id"] == args.task_id:
                    task["completed"] = True
                    found = True
                    try:
                        save_tasks(tasks)
                    except OSError:
                        print("Не удалось записать файл tasks.json")
                        return 1
                    else:
                        break

            if not found:
                print("Задача не найдена")
                return 1

        elif args.command == "edit":
            if not args.task_name.strip():
                print("Название задачи не может быть пустым")
                return 1

            for task in tasks:
                if task["id"] == args.task_id:
                    task["title"] = args.task_name
                    break
            else:
                print("Задача не найдена")
                return 1

            try:
                save_tasks(tasks)
            except OSError:
                print("Не удалось записать файл tasks.json")
                return 1

        elif args.command == "delete":
            found = False

            for task in tasks:
                if task["id"] == args.task_id:
                    found = True
                    tasks.remove(task)
                    try:
                        save_tasks(tasks)
                    except OSError:
                        print("Не удалось записать файл tasks.json")
                        return 1
                    else:
                        break

            if not found:
                print("Задача не найдена")
                return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
