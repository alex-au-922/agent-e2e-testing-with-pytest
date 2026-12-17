"""Run seven live demos in order, or use --all for all thirteen experiments."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

from demo import AFTER, RECOVERY, REPEATED

SCENES = {
    "book": (11, "帮小林报一次名，佢收到嘅报名编号喺名单搵唔搵到？"),
    "words": (18, "Floci 净係回咗句说话，助手会唔会当咗小林报名成功？"),
    "model": (18, "Qwen 话要帮小林留位，咁就报咗名？"),
    "gap": (25, "17 个测试过晒。交多次同一份表，攞唔攞得返原本个编号？"),
    "restart": (26, "第一次报咗名但收唔到回复，换个 Lambda 再交，个报名编号会唔会变？"),
    "timeouts": (31, "登记之前同登记之后先至超时，助手再交一次，最后各扣咗几个位？"),
    "bug": (32, "小林只撳过一次确认。助手等唔到回复，再交表会唔会扣多咗个位？"),
    "fix": (35, "助手用返同一份表嘅确认号，再交一次会唔会扣多咗个位？"),
    "report": (36, "20 个测试全部通过，代码覆盖率有 100%，计咗边啲代码？"),
    "wrong": (39, "小林只报咗一次名，仲有 9 个位。点解佢有门票都入唔到场？"),
    "tickets": (41, "入场扫两次，退飞又撳两次，个系统会点处理？"),
    "race": (None, "两个人争最后一个位，同一份表交两次，边种情况会收到两个成功回复？"),
    "refactor": (43, "报名程式入面改咗个函数名，原本嗰 20 个测试使唔使改？"),
}
LIVE: tuple[str, ...] = ("book", "model", "restart", "bug", "fix", "wrong", "tickets")
ROOT = Path(__file__).resolve().parent


def location(scene: str) -> str:
    page, _ = SCENES[scene]
    return f"第 {page} 页" if page is not None else "单独练习"


def play(scene: str) -> None:
    _, question = SCENES[scene]
    print(f"\n{location(scene)}    {question}", flush=True)
    print(f"净係跑呢段    uv run --locked demo.py {scene}", flush=True)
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
            f"{scene} 嘅退出码係 {process.returncode}，预期係 {expected}。睇返上面嘅输出。"
        )
    if scene == "bug" and not any("assert 8 == 9" in line for line in output):
        raise SystemExit("今次冇重现扣多一个位嘅情况。睇返上面嘅错误信息。")
    if scene == "wrong":
        log = "".join(output)
        mismatch = re.search(
            r"名单 1 笔，剩 9 位。名单编号 ([a-f0-9-]+)，回执编号 ([a-f0-9-]+)", log
        )
        if not (
            mismatch
            and mismatch[1] != mismatch[2]
            and "3 failed, 17 passed" in log
            and all(f"::{case}" in log for case in (AFTER, RECOVERY, REPEATED))
            and any(line.startswith("TOTAL") and "100.00%" in line for line in output)
        ):
            raise SystemExit("结果同预期唔一样。请对返失败嘅测试、报名编号同覆盖率。")
        print("\n小林只报咗一次名，仲有 9 个位。但佢收到嘅编号同名单对唔上。")
        print(f"名单记低嘅编号  {mismatch[1]}")
        print(f"小林收到嘅编号  {mismatch[2]}")
        print("代码覆盖率 100%  |  20 个测试入面，17 个通过，3 个失败。")
        print("失败嗰 3 个都要攞返原编号。超时再交、换个 Lambda 再交、两边同时交。")
    if expected:
        print("今次我特登改错一行，pytest 捉到个错。")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", choices=SCENES, default="book")
    parser.add_argument(
        "--all", action="store_true", help="Include the six optional scenes."
    )
    args = parser.parse_args()
    names = list(SCENES)
    order = names if args.all else list(LIVE)
    print("完整演示" if args.all else "广州现场", " · ".join(order))
    next_name: str | None = args.start
    while next_name is not None:
        _, question = SCENES[next_name]
        part = (
            f"{order.index(next_name) + 1}/{len(order)}"
            if next_name in order
            else "备查"
        )
        print(f"\n下一段  {part}  {next_name}  {question}  （{location(next_name)}）")
        try:
            selection = input(
                "按 Enter 跑呢段，打段名可以跳去嗰段，打 q 退出  > "
            ).strip()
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
