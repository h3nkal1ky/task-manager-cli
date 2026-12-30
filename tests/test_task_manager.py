import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

import main


@pytest.fixture
def run_cli(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def run(*args):
        monkeypatch.setattr(sys, "argv", ["main.py", *args])
        return main.main()

    return run


@pytest.fixture
def existing_tasks(tmp_path):
    tasks = [
        {"id": 1, "title": "Python", "completed": False},
        {"id": 3, "title": "SQL", "completed": True},
    ]
    (tmp_path / "tasks.json").write_text(json.dumps(tasks), encoding="utf-8")
    return tasks


def read_tasks(tmp_path):
    return json.loads((tmp_path / "tasks.json").read_text(encoding="utf-8"))


def test_add_creates_file(run_cli, tmp_path):
    assert run_cli("add", "Learn Python") == 0
    assert read_tasks(tmp_path) == [
        {"id": 1, "title": "Learn Python", "completed": False}
    ]


def test_add_assigns_next_id(run_cli, tmp_path, existing_tasks):
    assert run_cli("add", "Git") == 0
    assert read_tasks(tmp_path) == existing_tasks + [
        {"id": 4, "title": "Git", "completed": False}
    ]


def test_list_empty(run_cli, capsys):
    assert run_cli("list") == 0
    assert capsys.readouterr().out == "Список задач пуст\n"


def test_list_tasks(run_cli, existing_tasks, capsys):
    assert run_cli("list") == 0
    assert capsys.readouterr().out.splitlines() == [
        "1 Python Pending",
        "3 SQL Completed",
    ]


@pytest.mark.parametrize(
    "status, expected",
    [("completed", "3 SQL Completed"), ("pending", "1 Python Pending")],
)
def test_list_by_status(run_cli, tmp_path, existing_tasks, capsys, status, expected):
    assert run_cli("list", "--status", status) == 0
    assert capsys.readouterr().out.splitlines() == [expected]
    assert read_tasks(tmp_path) == existing_tasks


def test_list_no_matching_tasks(run_cli, capsys):
    assert run_cli("add", "Python") == 0
    assert run_cli("list", "--status", "completed") == 0
    assert capsys.readouterr().out == "Список задач пуст\n"


def test_list_invalid_status(run_cli, capsys):
    with pytest.raises(SystemExit) as error:
        run_cli("list", "--status", "unknown")
    assert error.value.code == 2
    assert "--status" in capsys.readouterr().err


def test_done(run_cli, tmp_path, existing_tasks):
    assert run_cli("done", "1") == 0
    expected = [{**existing_tasks[0], "completed": True}, existing_tasks[1]]
    assert read_tasks(tmp_path) == expected


def test_edit(run_cli, tmp_path, existing_tasks):
    assert run_cli("edit", "1", "Advanced Python") == 0
    expected = [{**existing_tasks[0], "title": "Advanced Python"}, existing_tasks[1]]
    assert read_tasks(tmp_path) == expected


def test_delete(run_cli, tmp_path, existing_tasks):
    assert run_cli("delete", "1") == 0
    assert read_tasks(tmp_path) == [existing_tasks[1]]


@pytest.mark.parametrize(
    "args", [("done", "99"), ("edit", "99", "Git"), ("delete", "99")]
)
def test_missing_task(run_cli, tmp_path, existing_tasks, capsys, args):
    assert run_cli(*args) == 1
    assert "Задача не найдена" in capsys.readouterr().out
    assert read_tasks(tmp_path) == existing_tasks


@pytest.mark.parametrize("args", [("add", "  "), ("edit", "1", "")])
def test_empty_title(run_cli, tmp_path, existing_tasks, capsys, args):
    assert run_cli(*args) == 1
    assert "Название задачи не может быть пустым" in capsys.readouterr().out
    assert read_tasks(tmp_path) == existing_tasks


def test_corrupted_json(run_cli, tmp_path, capsys):
    path = tmp_path / "tasks.json"
    path.write_text("broken JSON", encoding="utf-8")
    assert run_cli("list") == 1
    assert "Файл tasks.json повреждён" in capsys.readouterr().out
    assert path.read_text(encoding="utf-8") == "broken JSON"


def test_read_error(run_cli, monkeypatch, capsys):
    monkeypatch.setattr(main, "load_tasks", Mock(side_effect=OSError))
    assert run_cli("list") == 1
    assert "Не удалось прочитать файл tasks.json" in capsys.readouterr().out


def test_write_error(run_cli, monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(main, "save_tasks", Mock(side_effect=OSError))
    assert run_cli("add", "Python") == 1
    assert "Не удалось записать файл tasks.json" in capsys.readouterr().out
    assert not (tmp_path / "tasks.json").exists()


def test_cli_process(tmp_path):
    script = Path(main.__file__).resolve()
    result = subprocess.run(
        [sys.executable, str(script), "add", "Learn Python"],
        cwd=tmp_path,
        check=False,
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert result.returncode == 0
    assert result.stderr == ""
    assert read_tasks(tmp_path) == [
        {"id": 1, "title": "Learn Python", "completed": False}
    ]
