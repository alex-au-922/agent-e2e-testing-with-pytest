"""Run seven live demos in order, or use --all for all twelve experiments."""

import argparse
import subprocess
import sys
from pathlib import Path

SCENES = {
    "book": (12, "帮小林报一个位。两边嘅编号系咪一样？"),
    "model": (17, "Qwen 叫人交表，张名单就一定有小林？"),
    "words": (18, "Floci 净系回一句固定嘅文字，会唔会出回执？"),
    "bug": (27, "助手又交咗一次表，应该仲有几个位？"),
    "fix": (31, "改好咗，再跑头先嗰个测试"),
    "timeouts": (32, "交表前后各试一次超时，结果会唔会唔同？"),
    "restart": (36, "重开之后，仲攞唔攞得返张回执？"),
    "gap": (41, "抽起重启测试，边一行冇行过？"),
    "report": (42, "加返个测试，写完就退出嗰行仲红唔红？"),
    "wrong": (45, "特登派错回执，覆盖率会唔会跌？"),
    "race": (48, "两个人争最后一个位，边个报到名？"),
    "refactor": (51, "改咗个方法名，原本嘅测试仲用唔用得？"),
}
LIVE: tuple[str, ...] = ("book", "model", "bug", "fix", "restart", "report", "refactor")
ROOT = Path(__file__).resolve().parent


def play(scene: str) -> None:
    page, question = SCENES[scene]
    print(f"\n第 {page} 页    {question}", flush=True)
    print(f"单独跑呢段    uv run --locked demo.py {scene}", flush=True)
    # Reuse the interpreter already selected by uv. Stream pytest live.
    output: list[str] = []
    with subprocess.Popen(
        [sys.executable, "demo.py", scene], cwd=ROOT, text=True, stdout=subprocess.PIPE
    ) as process:
        assert process.stdout is not None
        for line in process.stdout:
            print(line, end="", flush=True)
            output.append(line)
    expected = 1 if scene in ("bug", "wrong") else 0
    if process.returncode != expected:
        raise SystemExit(
            f"{scene} 嘅退出码系 {process.returncode}，预期系 {expected}。睇返上面嘅输出。"
        )
    if scene == "bug" and not any("assert 8 == 9" in line for line in output):
        raise SystemExit("今次冇见到多扣一个位。睇返上面，查清楚点解唔过。")
    if scene == "wrong" and not (
        any("3 failed, 11 passed" in line for line in output)
        and any(line.startswith("TOTAL") and "100%" in line for line in output)
    ):
        raise SystemExit("派错回执呢段同预期唔同。睇返边几个测试唔过同埋覆盖率。")
    if expected:
        print("今次特登改错一行，pytest 捉到个错。")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", choices=SCENES, default="book")
    parser.add_argument(
        "--all", action="store_true", help="Include the five optional scenes."
    )
    args = parser.parse_args()
    names = list(SCENES)
    order = names if args.all else list(LIVE)
    print("完整演示" if args.all else "广州现场", " · ".join(order))
    next_name: str | None = args.start
    while next_name is not None:
        page, question = SCENES[next_name]
        part = (
            f"{order.index(next_name) + 1}/{len(order)}"
            if next_name in order
            else "备查"
        )
        print(f"\n下一段  {part}  {next_name}  {question}  （原第 {page} 页）")
        try:
            selection = input("按 Enter 跑呢段，打名跳去另一段，q 退出  > ").strip()
        except EOFError:
            return
        if selection == "q":
            return
        if selection and selection not in SCENES:
            print("拣一段试吓  " + "  ".join(names))
            continue
        scene = selection or next_name
        play(scene)
        remaining = names[names.index(scene) + 1 :]
        next_name = next((name for name in remaining if name in order), None)


if __name__ == "__main__":
    main()
