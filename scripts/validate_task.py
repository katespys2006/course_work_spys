import argparse
from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Callable

DEFAULT_STABILITY_RUNS = 5
PYTEST_FAILED_EXIT_CODE = 1


@dataclass(frozen=True)
class ValidationReport:
    task_id: str
    passed: bool
    summary: str


CommandRunner = Callable[..., subprocess.CompletedProcess[str]]


def _default_run(
    cmd: list[str], cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def _docker_build(root: Path, task_id: str, image: str, run: CommandRunner) -> subprocess.CompletedProcess[str]:
    return run(
        [
            "docker",
            "build",
            "-q",
            "-f",
            str(root / "docker" / "Dockerfile.task"),
            "--build-arg",
            f"TASK_ID={task_id}",
            "-t",
            image,
            str(root),
        ]
    )


def _docker_pytest(
    image: str,
    target_args: list[str],
    run: CommandRunner,
    mounts: list[str] | None = None,
) -> subprocess.CompletedProcess[str]:
    cmd = ["docker", "run", "--rm", "--network", "none", "-e", "PYTHONDONTWRITEBYTECODE=1"]
    for mount in mounts or []:
        cmd.extend(["-v", mount])
    cmd.extend([image, "python", "-m", "pytest", "-q", "-p", "no:cacheprovider", *target_args])
    return run(cmd)


def _apply_patch(repo_dir: Path, patch_file: Path, run: CommandRunner) -> subprocess.CompletedProcess[str]:
    return run(["git", "apply", str(patch_file)], cwd=repo_dir)


def _check_paths(root: Path, task_id: str) -> tuple[Path, Path, Path] | str:
    task_dir = root / "tasks" / task_id
    repo_dir = task_dir / "repo"
    dod_dir = task_dir / "dod"
    patch_file = task_dir / "reference" / "patch.diff"
    dockerfile = root / "docker" / "Dockerfile.task"

    if not dockerfile.is_file():
        return f"Не знайдено Dockerfile: {dockerfile}"
    if not repo_dir.is_dir():
        return f"Не знайдено каталог repo/: {repo_dir}"
    if not dod_dir.is_dir():
        return f"Не знайдено каталог dod/: {dod_dir}"
    if not patch_file.is_file():
        return f"Не знайдено еталонний патч: {patch_file}"
    return repo_dir, dod_dir, patch_file


def validate_task(
    task_id: str,
    root: Path | None = None,
    runs: int = DEFAULT_STABILITY_RUNS,
    run: CommandRunner = _default_run,
) -> ValidationReport:
    if runs < 1:
        raise ValueError("runs must be at least 1")

    project_root = (root or Path(__file__).resolve().parent.parent).resolve()
    paths = _check_paths(project_root, task_id)
    if isinstance(paths, str):
        summary = f"Задача: {task_id}\nПомилка: {paths}\nПідсумок: FAIL"
        return ValidationReport(task_id=task_id, passed=False, summary=summary)

    repo_dir, dod_dir, patch_file = paths
    image = f"coursework-validate-{task_id}"
    lines = [f"Задача: {task_id}"]

    build = _docker_build(project_root, task_id, image, run)
    if build.returncode != 0:
        detail = (build.stderr or build.stdout).strip()
        lines.append(f"Збірка Docker: FAIL (код {build.returncode}) {detail}".rstrip())
        lines.append("Підсумок: FAIL")
        return ValidationReport(task_id=task_id, passed=False, summary="\n".join(lines))

    dod_mount = f"{dod_dir.resolve()}:/dod:ro"

    unpatched_visible = _docker_pytest(image, [], run)
    unpatched_hidden = _docker_pytest(image, ["/dod"], run, mounts=[dod_mount])
    check_a_ok = (
        unpatched_visible.returncode == PYTEST_FAILED_EXIT_CODE
        and unpatched_hidden.returncode == PYTEST_FAILED_EXIT_CODE
    )
    status_a = "ОК" if check_a_ok else "FAIL"
    lines.append(
        f"(а) без патча: видимі код {unpatched_visible.returncode}, "
        f"приховані код {unpatched_hidden.returncode} — {status_a}"
    )

    check_b_ok = False
    check_c_ok = False
    passed_runs = 0

    with tempfile.TemporaryDirectory() as tmp:
        patched_repo = Path(tmp) / "repo"
        shutil.copytree(repo_dir, patched_repo)

        patch_result = _apply_patch(patched_repo, patch_file.resolve(), run)
        if patch_result.returncode != 0:
            detail = (patch_result.stderr or patch_result.stdout).strip()
            lines.append(f"(б) застосування патча: FAIL (код {patch_result.returncode}) {detail}".rstrip())
            lines.append(f"(в) стабільність ({runs} запусків): пропущено — FAIL")
        else:
            mounts = [f"{patched_repo.resolve()}:/task:ro", dod_mount]
            patched_visible = _docker_pytest(image, [], run, mounts=mounts)
            patched_hidden = _docker_pytest(image, ["/dod"], run, mounts=mounts)
            check_b_ok = patched_visible.returncode == 0 and patched_hidden.returncode == 0
            status_b = "ОК" if check_b_ok else "FAIL"
            lines.append(
                f"(б) з патчем: видимі код {patched_visible.returncode}, "
                f"приховані код {patched_hidden.returncode} — {status_b}"
            )

            for _ in range(runs):
                combined = _docker_pytest(image, ["tests", "/dod"], run, mounts=mounts)
                if combined.returncode == 0:
                    passed_runs += 1
            check_c_ok = passed_runs == runs
            status_c = "ОК" if check_c_ok else "FAIL"
            lines.append(f"(в) стабільність ({runs} запусків): {passed_runs}/{runs} успішні — {status_c}")

    overall = check_a_ok and check_b_ok and check_c_ok
    lines.append(f"Підсумок: {'OK' if overall else 'FAIL'}")
    return ValidationReport(task_id=task_id, passed=overall, summary="\n".join(lines))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("task_id")
    parser.add_argument("--runs", type=int, default=DEFAULT_STABILITY_RUNS)
    args = parser.parse_args(argv)

    report = validate_task(args.task_id, runs=args.runs)
    print(report.summary)
    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
