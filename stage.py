"""Run seven live demos in order, or use --all for all twelve experiments."""

import argparse
import subprocess
import sys
from pathlib import Path

SCENES = {
    "book": (11, "由报名入口试一次。回执同名单嘅编号对唔对得上？"),
    "words": (15, "Floci 净系回固定文字，个助手会唔会派飞？"),
    "model": (17, "Qwen 要求交表，张名单就一定有小林？"),
    "gap": (24, "抽起重开程式嗰条测试，第 121 行仲有冇人试过？"),
    "restart": (25, "写完就停，重开攞唔攞得返原本张飞？边条测试行过呢度？"),
    "timeouts": (30, "写入之前同之后超时，重试要做嘅嘢有咩分别？"),
    "bug": (31, "名单已经写好，再交一次，点解净返 8 个位？"),
    "fix": (34, "用返同一个确认号。试两次，最后扣咗几个位？"),
    "report": (35, "14 个测试跑完，100% 计紧边啲代码？"),
    "wrong": (38, "特登派错回执。边个会捉到，pytest 定 coverage.py？"),
    "race": (46, "两个人争最后一位，同一个人交两次表，有咩分别？"),
    "refactor": (48, "改咗里面个方法名，原本 14 个测试要改几多？"),
}
LIVE: tuple[str, ...] = ("book", "model", "restart", "bug", "fix", "wrong", "race")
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
        print(f"\n下一段  {part}  {next_name}  {question}  （第 {page} 页）")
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
