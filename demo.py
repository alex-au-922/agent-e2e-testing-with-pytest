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
RECOVERY = "test_fresh_lambda_recovers_booking_after_commit[two-lambdas]"
REPEATED = "test_two_lambdas_submit_the_same_confirmation[two-lambdas]"
CASES = {
    "book": "test_one_confirmation_takes_one_seat",
    "model": "test_model_requests_tool_without_writing",
    "words": "test_text_only_reply_cannot_complete_booking",
    "bug": AFTER,
    "fix": AFTER,
    "timeouts": "test_retry_reserves_one_seat",
    "restart": RECOVERY,
    "tickets": "test_tickets",
    "race": f"test_two_people_compete or {REPEATED}",
}


def run(*args: str, cwd: Path = ROOT) -> None:
    print(f"$ python -m {shlex.join(args)}", flush=True)
    process = subprocess.run([sys.executable, "-m", *args], cwd=cwd, check=False)
    if process.returncode:
        raise SystemExit(process.returncode)


def variant(destination: Path, name: str) -> None:
    """Copy only the application and unchanged tests. Never edit the checkout."""
    for folder in ("src", "tests"):
        shutil.copytree(
            ROOT / folder,
            destination / folder,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    for name_of_file in ("pyproject.toml", "uv.lock"):
        shutil.copyfile(ROOT / name_of_file, destination / name_of_file)
    call = "self.store.reserve(self.confirmation_id)"
    if name == "bug":
        changes = [("agent.py", call, "self.store.reserve(self._call_ids[-1])")]
    elif name == "wrong":
        changes = [("booking.py", "return original_id", "return booking_id")]
    else:
        changes = [
            ("booking.py", "def reserve(self,", "def reserve_seat(self,"),
            ("agent.py", call, "self.store.reserve_seat(self.confirmation_id)"),
        ]
    for filename, before, after in changes:
        source = destination / "src" / filename
        text = source.read_text(encoding="utf-8")
        if text.count(before) != 1:
            raise RuntimeError(f"Expected exactly one occurrence of {before!r}")
        print(f"- {before}\n+ {after}", flush=True)
        source.write_text(text.replace(before, after), encoding="utf-8")


def wrong_receipt() -> None:
    """Produce coverage even for a failing change, then preserve pytest's exit code."""
    with TemporaryDirectory(prefix="receipt-") as directory:
        scratch = Path(directory)
        variant(scratch, "wrong")
        try:
            run("pytest", "-q", "--tb=short", cwd=scratch)
        finally:
            run("coverage", "combine", "-q", cwd=scratch)
            run("coverage", "report", "-m", cwd=scratch)
            run(
                "coverage",
                "html",
                "--show-contexts",
                "--fail-under=0",
                "-d",
                str(ROOT / "output/htmlcov/wrong"),
                cwd=scratch,
            )


def report(scenario: str) -> None:
    run("coverage", "combine", "-q")
    target = Path("output/htmlcov", scenario)
    if scenario == "report":
        run("coverage", "report", "-m", "--fail-under=100")
    elif scenario == "gap":
        run("coverage", "report", "-m", "--fail-under=0")
    run("coverage", "html", "--show-contexts", "--fail-under=0", "-d", str(target))
    if scenario == "report":
        run("coverage", "json")
    report_file = ROOT / target / "index.html"
    print(f"报告  {report_file.as_uri()}", flush=True)

    # Verify the line that gives a previous receipt back, even when the source moves.
    coverage = Coverage(
        config_file=str(ROOT / "pyproject.toml"),
        data_file=str(ROOT / "output/coverage/.coverage"),
    )
    coverage.load()
    source = ROOT / "src" / "booking.py"
    (receipt_line,) = [
        n
        for n, text in enumerate(source.read_text().splitlines(), 1)
        if text.strip() == "return original_id"
    ]
    contexts = (
        coverage.get_data()
        .contexts_by_lineno(source.relative_to(ROOT).as_posix())
        .get(receipt_line, [])
    )
    if scenario == "gap":
        missing = coverage.analysis2(str(source))[3]
        if receipt_line not in missing or contexts:
            raise RuntimeError(f"Expected a gap at booking.py:{receipt_line}")
        print(
            f"未跑到  booking.py 第 {receipt_line} 行  攞返原本个报名编号", flush=True
        )
        return
    expected = {
        "restart": {RECOVERY},
        "fix": {AFTER},
        "report": {AFTER, RECOVERY, REPEATED},
    }[scenario]
    if set(contexts) != expected:
        raise RuntimeError(
            f"Unexpected contexts at booking.py:{receipt_line}: {contexts}"
        )
    print(f"booking.py 第 {receipt_line} 行  |  {len(contexts)} ctx", flush=True)
    for test_name in sorted(contexts):
        print(f"  ←  {test_name}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "scene", choices=[*CASES, "prepare", "refactor", "gap", "report", "wrong"]
    )
    scene: str = parser.parse_args().scene
    if scene == "prepare":
        print(
            "准备报名 Lambda、Floci、本机模型同 OpenResty。第一次要联网。", flush=True
        )
        checks = " or ".join(CASES[name] for name in ("model", "book", "fix", "words"))
        run("pytest", "-q", "-s", "--tb=short", "-k", checks)
        print("准备好。台上跑 uv run --locked --offline stage.py")
        return
    if scene == "wrong":
        wrong_receipt()
        return
    if scene == "gap":
        run(
            "pytest",
            "-q",
            "-k",
            f"not ({RECOVERY} or {AFTER} or {REPEATED})",
        )
    elif scene == "report":
        run("pytest", "-q")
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
    if scene in ("gap", "restart", "fix", "report"):
        report(scene)


if __name__ == "__main__":
    main()
