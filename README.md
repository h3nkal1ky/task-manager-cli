# Task Manager CLI

## Description

A simple command-line task manager written in Python.

This project was created to develop practical Python programming skills, including command-line interfaces, file handling, JSON serialization, and exception handling.

## Features

- Add new tasks.
- Display all tasks or filter by completion status.
- Mark tasks as completed.
- Rename tasks by ID.
- Delete tasks by ID.
- Store tasks in a JSON file.
- Handle invalid input and file errors.

## Requirements

- Python 3.8 or higher.
- No external dependencies.

## Usage

**Add a task:**

`python3 main.py add "Learn Python"`

**Display all tasks:**

`python3 main.py list`

**Display completed tasks:**

`python3 main.py list --status completed`

**Display pending tasks:**

`python3 main.py list --status pending`

**Mark a task as completed:**

`python3 main.py done 1`

**Rename a task:**

`python3 main.py edit 1 "Practice Python"`

**Delete a task:**

`python3 main.py delete 1`

**Display help:**

`python3 main.py --help`

## Data Storage

Tasks are stored locally in the `tasks.json` file, which is created automatically when the first task is saved.

## Technologies

- Python
- argparse
- pathlib
- JSON
