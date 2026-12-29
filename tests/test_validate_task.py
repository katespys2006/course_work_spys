from pathlib import Path
import subprocess

import pytest

from scripts.validate_task import main, validate_task


def _make_fake_task(root: Path, task_id: str = "task-01") -> None:
    (root / "docker").mkdir(parents=True)
    (root / "docker" / "Dockerfile.task").write_text("FROM python:3.12-slim\n", encoding="utf-8")
    task_dir = root / "tasks" / task_id
    (task_dir / "repo" / "tests").mkdir(parents=True)
    (task_dir / "repo" / "tests" / "test_sample.py").write_text("", encoding="utf-8")
    (task_dir / "dod").mkdir(parents=True)
    (task_dir / "reference").mkdir(parents=True)
    (task_dir / "reference" / "patch.diff").write_text("", encoding="utf-8")


def _result(returncode: int, stdout: str = "", stderr: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(args=[], returncode=returncode, stdout=stdout, stderr=stderr)


def _sequence_runner(codes: list[int]):
    iterator = iter(codes)

    def runner(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        return _result(next(iterator))

    return runner


def test_validate_task_success(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    codes = [0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0]
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner(codes))
    assert report.passed is True
    assert "5/5 успішні — ОК" in report.summary
    assert "Підсумок: OK" in report.summary


def test_validate_task_fails_when_unpatched_visible_passes(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    codes = [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0]
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner(codes))
    assert report.passed is False
    assert "(а) без патча" in report.summary
    assert "FAIL" in report.summary


def test_validate_task_fails_when_unpatched_returns_infra_error(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    codes = [0, 125, 1, 0, 0, 0, 0, 0, 0, 0, 0]
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner(codes))
    assert report.passed is False
    assert "видимі код 125" in report.summary


def test_validate_task_fails_when_unpatched_hidden_passes(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    codes = [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner(codes))
    assert report.passed is False
    assert "приховані код 0 — FAIL" in report.summary


def test_validate_task_fails_when_patch_fails(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    codes = [0, 1, 1, 1]
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner(codes))
    assert report.passed is False
    assert "застосування патча: FAIL" in report.summary


def test_validate_task_fails_when_patched_tests_fail(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    codes = [0, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0]
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner(codes))
    assert report.passed is False
    assert "(б) з патчем" in report.summary
    assert "приховані код 1 — FAIL" in report.summary


def test_validate_task_fails_when_stability_run_fails(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    codes = [0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0]
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner(codes))
    assert report.passed is False
    assert "4/5 успішні — FAIL" in report.summary


def test_validate_task_fails_when_docker_build_fails(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    report = validate_task("task-01", root=tmp_path, runs=5, run=_sequence_runner([1]))
    assert report.passed is False
    assert "Збірка Docker: FAIL" in report.summary


def test_validate_task_missing_task_dir(tmp_path: Path) -> None:
    (tmp_path / "docker").mkdir(parents=True)
    (tmp_path / "docker" / "Dockerfile.task").write_text("FROM python:3.12-slim\n", encoding="utf-8")
    report = validate_task("task-99", root=tmp_path, runs=5, run=_sequence_runner([]))
    assert report.passed is False
    assert "Не знайдено каталог repo/" in report.summary


def test_validate_task_invalid_runs(tmp_path: Path) -> None:
    _make_fake_task(tmp_path)
    with pytest.raises(ValueError):
        validate_task("task-01", root=tmp_path, runs=0, run=_sequence_runner([]))


def test_main_exit_code_and_output(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    from scripts import validate_task as mod

    monkeypatch.setattr(
        mod,
        "validate_task",
        lambda task_id, runs: mod.ValidationReport(task_id=task_id, passed=True, summary=f"ok {task_id} {runs}"),
    )
    assert main(["task-01"]) == 0
    assert capsys.readouterr().out.strip() == "ok task-01 5"

    monkeypatch.setattr(
        mod,
        "validate_task",
        lambda task_id, runs: mod.ValidationReport(task_id=task_id, passed=False, summary="fail"),
    )
    assert main(["task-01", "--runs", "3"]) == 1
    assert capsys.readouterr().out.strip() == "fail"
