from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_harness_has_only_requested_package_initializers():
    actual = {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "harness").rglob("*.py")
    }
    expected = {
        "harness/__init__.py",
        "harness/llm/__init__.py",
        "harness/tools/__init__.py",
        "harness/agents/__init__.py",
        "harness/metrics/__init__.py",
        "harness/runner/__init__.py",
    }

    assert actual == expected


def test_all_task_placeholders_have_the_required_structure():
    tasks = ROOT / "tasks"
    task_directories = {
        path.name for path in tasks.iterdir() if path.is_dir()
    }
    expected = {f"task-{number:02d}" for number in range(1, 17)}

    assert task_directories == expected

    for task_name in expected:
        task = tasks / task_name
        assert (task / "TASK.md").is_file()
        assert (task / "repo").is_dir()
        assert (task / "dod").is_dir()
        assert (task / "reference").is_dir()


def test_task_image_copies_only_the_selected_repository():
    dockerfile = (ROOT / "docker" / "Dockerfile.task").read_text()

    assert "COPY tasks/${TASK_ID}/repo/ /task/" in dockerfile
    assert "COPY . " not in dockerfile


def test_unimplemented_commands_fail_with_the_requested_message():
    makefile = (ROOT / "Makefile").read_text()

    for target in ("task", "run", "analyze"):
        assert f"{target}:\n\t@printf '%s\\n' 'ще не реалізовано'; exit 1" in makefile
