"""Run the same public-interface checks on stage and at home."""

import argparse
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from coverage import Coverage

ROOT = Path(__file__).resolve().parent
AFTER = "test_retry_reserves_one_seat[timeout-after-commit]"
RECOVERY = "test_fresh_process_recovers_booking_after_commit"
CASES = {
    "book": "test_one_confirmation_takes_one_seat",
    "model": "test_model_requests_tool_without_writing",
    "words": "test_text_only_reply_cannot_complete_booking",
    "bug": AFTER,
    "fix": AFTER,
    "timeouts": "test_retry_reserves_one_seat",
    "restart": RECOVERY,
    "race": "test_two_people_compete or test_two_processes_submit",
}


def run(*args: str, cwd: Path = ROOT) -> None:
    print(f"$ python -m {shlex.join(args)}", flush=True)
    process = subprocess.run([sys.executable, "-m", *args], cwd=cwd, check=False)
    if process.returncode:
        raise SystemExit(process.returncode)


def variant(destination: Path, name: str) -> None:
    """Copy only the application and unchanged tests. Never edit the checkout."""
    for folder in ("agent_testing_demo", "tests"):
        shutil.copytree(
            ROOT / folder,
            destination / folder,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    shutil.copyfile(ROOT / "pyproject.toml", destination / "pyproject.toml")
    source = destination / "agent_testing_demo" / "booking.py"
    text = source.read_text(encoding="utf-8")
    if name == "bug":
        changes = [("store.reserve(confirmation_id)", "store.reserve(call_id)")]
    elif name == "wrong":
        changes = [("return original_id, False", "return booking_id, False")]
    else:
        changes = [
            ("def reserve(self,", "def reserve_seat(self,"),
            ("store.reserve(confirmation_id)", "store.reserve_seat(confirmation_id)"),
        ]
    for before, after in changes:
        if text.count(before) != 1:
            raise RuntimeError(f"Expected exactly one occurrence of {before!r}")
        print(f"- {before}\n+ {after}", flush=True)
        text = text.replace(before, after)
    source.write_text(text, encoding="utf-8")


def wrong_receipt() -> None:
    """Produce coverage even for a failing change, then preserve pytest's exit code."""
    with TemporaryDirectory(prefix="receipt-") as directory:
        scratch = Path(directory)
        variant(scratch, "wrong")
        try:
            run("coverage", "run", "-m", "pytest", "-q", "--tb=short", cwd=scratch)
        finally:
            run("coverage", "combine", "-q", cwd=scratch)
            run("coverage", "report", "-m", cwd=scratch)
            run(
                "coverage",
                "html",
                "--show-contexts",
                "-d",
                str(ROOT / "htmlcov" / "wrong"),
                cwd=scratch,
            )


def report(scenario: str) -> None:
    run("coverage", "combine", "-q")
    target = Path("htmlcov", scenario)
    if scenario == "report":
        run("coverage", "report", "-m", "--fail-under=100")
    elif scenario == "gap":
        run("coverage", "report", "-m")
    run("coverage", "html", "--show-contexts", "-d", str(target))
    report_file = ROOT / target / "index.html"
    print(f"报告  {report_file.as_uri()}", flush=True)

    # Verify the name on the actual crash line, even when the source moves.
    coverage = Coverage(
        config_file=str(ROOT / "pyproject.toml"), data_file=str(ROOT / ".coverage")
    )
    coverage.load()
    source = ROOT / "agent_testing_demo" / "booking.py"
    (crash_line,) = [
        n
        for n, text in enumerate(source.read_text().splitlines(), 1)
        if text.strip() == "os._exit(CRASH_EXIT_CODE)"
    ]
    contexts = coverage.get_data().contexts_by_lineno(str(source)).get(crash_line, [])
    if scenario == "gap":
        missing = coverage.analysis2(str(source))[3]
        if crash_line not in missing or contexts:
            raise RuntimeError(f"Expected a gap at booking.py:{crash_line}")
        print(f"未跑到  booking.py 第 {crash_line} 行  写入后立即退出", flush=True)
        return
    node_id = f"tests/test_booking.py::{RECOVERY}"
    if node_id not in contexts:
        raise RuntimeError(f"Missing {node_id} at booking.py:{crash_line}")
    print(f"booking.py 第 {crash_line} 行  ←  {RECOVERY}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "scene", choices=[*CASES, "prepare", "refactor", "gap", "report", "wrong"]
    )
    scene: str = parser.parse_args().scene
    if scene == "prepare":
        print("准备本机模型、Floci 同 OpenResty。第一次需要联网下载。", flush=True)
        checks = " or ".join(CASES[name] for name in ("model", "book", "fix"))
        run("pytest", "-q", "-s", "--tb=short", "-k", checks)
        print("准备好。台上跑 uv run --locked --offline stage.py")
        return
    if scene == "wrong":
        wrong_receipt()
        return
    if scene in ("gap", "restart", "report"):
        run("coverage", "erase")
    if scene == "gap":
        run("coverage", "run", "-m", "pytest", "-q", "-k", f"not {RECOVERY}")
    elif scene == "report":
        run("coverage", "run", "-m", "pytest", "-q")
    elif scene == "refactor":
        with TemporaryDirectory(prefix="rename-") as directory:
            scratch = Path(directory)
            variant(scratch, scene)
            run("pytest", "-q", cwd=scratch)
    else:
        args = ("pytest", "-q", "-s", "--tb=short", "-k", CASES[scene])
        if scene == "bug":
            with TemporaryDirectory(prefix="booking-") as directory:
                scratch = Path(directory)
                variant(scratch, scene)
                run(*args, cwd=scratch)
        else:
            run(*args)
    if scene in ("gap", "restart", "report"):
        report(scene)


if __name__ == "__main__":
    main()
