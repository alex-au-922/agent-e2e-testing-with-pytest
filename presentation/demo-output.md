# 本机实跑输出节录

[台上提示](../PRESENTER.md) · [逐页讲稿](notes.md) · [PowerPoint](agent-e2e-guangzhou.pptx)

2026 年 12 月 15 日喺本机跑齐 12 段，现场会示范其中 7 段。以下系预演记录。每次回执编号都会变，同一轮入面对就得。每段保留核对结果要睇嘅原始输出，删咗机器路径、进度条同部分重复信息。

[12 book](#book) · [17 model](#model) · [18 words](#words) · [27 bug](#bug) · [31 fix](#fix) · [32 timeouts](#timeouts) · [36 restart](#restart) · [41 gap](#gap) · [42 report](#report) · [45 wrong](#wrong) · [48 race](#race) · [51 refactor](#refactor)

## book

**第 12 页**　帮小林报一个位

`uv run --locked demo.py book`

```text
报名回执  67c5cb62-4b05-4b04-9f44-5f41f0aeb7a1
独立查表  67c5cb62-4b05-4b04-9f44-5f41f0aeb7a1
报名 1 笔  |  空位 10 → 9  |  编号一致
1 passed, 20 deselected in 2.57s
```

## model

**第 17 页**　Demo 2　两次都冇回音，会唔会试第三次？

`uv run --locked demo.py model`

pytest 扮报名工具，两次都答「结果未知」。今次净系验剧本会唔会停，实际执行工具 0 次，写入 0 笔。

```text
收到确认单  →  要求调用 reserve
第一次结果未知  →  再要求调用一次 reserve
第二次结果未知  →  停低报错，冇第三次调用
1 passed in 0.24s
```

## words

**第 18 页**　如果模型净系讲句「帮你报咗」呢？

`uv run --locked demo.py words`

```text
模型只说已确认  |  应用拒绝发回执  |  报名 0 笔  |  空位 10
1 passed, 20 deselected in 1.98s
```

## bug

**第 27 页**　等唔到回执，助手又交咗一次表

`uv run --locked demo.py bug`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- store.reserve(confirmation_id)
+ store.reserve(call_id)
$ python -m pytest -q -s --tb=short -k 'test_retry_reserves_one_seat[timeout-after-commit]'
首次写入  6642d1b6-1dcc-4f44-b13a-dc17b863f50d  |  回执被延迟
重试回执  2a7549ed-1f22-4448-84f6-75c613b2a1d7
确认 1 次  |  工具执行 2 次  |  报名 2 笔  |  空位 10 → 8
    assert remaining == 9, "一次确认只能占一个名额"
E   AssertionError: 一次确认只能占一个名额
E   assert 8 == 9
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 20 deselected in 4.95s
```

## fix

**第 31 页**　改好咗，再跑头先嗰个测试

`uv run --locked demo.py fix`

```text
首次写入  dac30483-5537-4ec9-94a1-dc6a34a1a501  |  回执被延迟
重试回执  dac30483-5537-4ec9-94a1-dc6a34a1a501
确认 1 次  |  工具执行 2 次  |  报名 1 笔  |  空位 10 → 9
1 passed, 20 deselected in 4.86s
```

## timeouts

**第 32 页**　换个位置超时，验收嗰几行要唔要改？

`uv run --locked demo.py timeouts`

```text
首次请求被拦住，尚未写入
重试回执  aa5bacee-d304-46f6-9dea-b953a237107a
确认 1 次  |  工具执行 2 次  |  报名 1 笔  |  空位 10 → 9

首次写入  1f5e924b-9824-48b0-af25-0ad99e25e5db  |  回执被延迟
重试回执  1f5e924b-9824-48b0-af25-0ad99e25e5db
确认 1 次  |  工具执行 2 次  |  报名 1 笔  |  空位 10 → 9
2 passed, 19 deselected in 7.74s
```

## restart

**第 36 页**　关咗个程式，再攞返张回执

`uv run --locked demo.py restart`

```text
程序中断  |  没收到回执  |  查表  8d51f2e0-a66b-4825-b0f3-6ee9432de1e3
重新启动  |  收到原编号  |  回执  8d51f2e0-a66b-4825-b0f3-6ee9432de1e3
重启前后  |  报名 1 笔    |  空位 9
1 passed, 20 deselected in 2.97s
booking.py 第 97 行  ←  test_fresh_process_recovers_booking_after_commit
```

## gap

**第 41 页**　20 个测试都过晒，仲漏咗啲乜？

`uv run --locked demo.py gap`

```text
20 passed, 1 deselected in 13.84s
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py             47      1      8      1    96%   97
TOTAL                                    120      1     24      1    99%
未跑到  booking.py 第 97 行  写入后立即退出
```

## report

**第 42 页**　Demo 6　加返个测试，第 97 行仲红唔红？

`uv run --locked demo.py report`

```text
$ python -m coverage erase
$ python -m coverage run -m pytest -q
21 passed in 14.77s
$ python -m coverage combine -q
$ python -m coverage report -m --fail-under=100
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py             47      0      8      0   100%
TOTAL                                    120      0     24      0   100%
booking.py 第 97 行  ←  test_fresh_process_recovers_booking_after_commit
```

## wrong

**第 45 页**　派错回执，再跑同一批测试

`uv run --locked demo.py wrong`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- return original_id, False
+ return booking_id, False
$ python -m coverage run -m pytest -q --tb=no
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_booking.py::test_two_processes_submit_the_same_confirmation
FAILED tests/test_booking.py::test_fresh_process_recovers_booking_after_commit
3 failed, 18 passed in 14.66s
$ python -m coverage combine -q
$ python -m coverage report -m
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py             47      0      8      0   100%
TOTAL                                    120      0     24      0   100%
```

## race

**第 48 页**　交咗两次表，应该派几张回执？

`uv run --locked demo.py race`

```text
最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0

同一次确认  |  2 个进程  |  同一个编号  |  报名 1 笔  |  空位 9
2 passed, 19 deselected in 3.20s
```

## refactor

**第 51 页**　Demo 7　入面改咗名，测试要改几行？

`uv run --locked demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- store.reserve(confirmation_id)
+ store.reserve_seat(confirmation_id)
21 passed in 14.62s
```
