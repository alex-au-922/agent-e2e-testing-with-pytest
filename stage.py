"""Run the actual demos in slide order. Enter advances, a scene name jumps."""

import argparse
import subprocess
import sys
from pathlib import Path

SCENES = {
    "book": (12, "帮小林报一个位。两边嘅编号系咪一样？"),
    "words": (16, "助手净系话报咗名，张表会唔会有记录？"),
    "bug": (25, "助手又交咗一次表，应该仲有几个位？"),
    "fix": (29, "改好咗，再跑头先嗰个测试"),
    "timeouts": (30, "交表前后各试一次超时，结果会唔会唔同？"),
    "restart": (34, "重开之后，仲攞唔攞得返张回执？"),
    "gap": (39, "抽起重启测试，边一行冇行过？"),
    "report": (40, "加返个测试，第 97 行仲红唔红？"),
    "wrong": (43, "特登派错回执，覆盖率会唔会跌？"),
    "race": (46, "两个人争最后一个位，边个报到名？"),
    "refactor": (49, "改咗个方法名，原本嘅测试仲用唔用得？"),
}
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
        any("3 failed, 18 passed" in line for line in output)
        and any(line.startswith("TOTAL") and "100%" in line for line in output)
    ):
        raise SystemExit("派错回执呢段同预期唔同。睇返边几个测试唔过同埋覆盖率。")
    if expected:
        print("今次特登改错一行，pytest 捉到个错。")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", choices=SCENES, default="book")
    args = parser.parse_args()
    names = list(SCENES)
    index = names.index(args.start)
    print("拣一段试吓  " + "  ".join(names))
    while index < len(names):
        next_name = names[index]
        page, question = SCENES[next_name]
        print(f"\n下一段  {page} 页  {next_name}  {question}")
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
        index = names.index(scene) + 1


if __name__ == "__main__":
    main()
