# 本机实跑输出节录

[台上提示](../PRESENTER.md) · [逐页讲稿](notes.md) · [PowerPoint](agent-e2e-guangzhou.pptx)

2026 年 12 月 15 日喺本机跑齐 12 段，现场会示范其中 7 段。以下系预演记录。每次回执编号都会变，同一轮入面对就得。每段保留核对结果要睇嘅原始输出，删咗机器路径、进度条同部分重复信息。

[11 book](#book) · [15 words](#words) · [17 model](#model) · [24 gap](#gap) · [25 restart](#restart) · [30 timeouts](#timeouts) · [31 bug](#bug) · [34 fix](#fix) · [35 report](#report) · [38 wrong](#wrong) · [46 race](#race) · [48 refactor](#refactor)

## book

**第 11 页**　睇唔到里面嘅代码，点验收张飞？

`uv run --locked demo.py book`

```text
报名回执  3fb90f1d-346a-428f-aa6d-3aeacf2cc064
独立查表  3fb90f1d-346a-428f-aa6d-3aeacf2cc064
工具执行 1 次  |  名单 1 笔  |  剩 9 个位  |  编号一致
1 passed, 13 deselected in 6.74s
```

## words

**第 15 页**　点样经 Floci 问本机模型？

`uv run --locked demo.py words`

```text
Floci 默认回复  |  冇执行工具  |  冇发回执  |  报名 0 笔  |  空位 10
1 passed, 13 deselected in 2.59s
```

## model

**第 17 页**　净系问 Qwen，佢识唔识分几时要交表？

`uv run --locked demo.py model`

pytest 经 Floci 嘅 Bedrock 接口问本机 Qwen。收到 1 个工具请求，今次唔执行。再直接查表，名单仍然系空嘅。

```text
「我确认报名，帮我留一个位。」
确认报名  |  qwen3-1.7b → toolUse  reserve
「我净系问吓，唔报名。」
只系查询  |  qwen3-1.7b → 文字答复，冇叫工具
净系问模型  |  工具执行 0 次  |  名单 0 笔  |  剩 10 个位
1 passed, 13 deselected in 6.98s
```

## gap

**第 24 页**　抽起重开程式嗰条测试，会漏咗边行？

`uv run --locked demo.py gap`

```text
13 passed, 1 deselected in 30.74s
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/__init__.py       0      0      0      0   100%
agent_testing_demo/__main__.py      30      0      2      0   100%
agent_testing_demo/booking.py       66      1     10      1    97%   121
TOTAL                               96      1     12      1    98%
未跑到  booking.py 第 121 行  写入后立即退出
```

## restart

**第 25 页**　写完就停，重开揾唔揾得返张飞？

`uv run --locked demo.py restart`

```text
程序中断  |  没收到回执  |  查表  0c61e1f7-7716-4b34-80f4-2eddac91eaf0
重新启动  |  收到原编号  |  回执  0c61e1f7-7716-4b34-80f4-2eddac91eaf0
重启前后  |  报名 1 笔    |  空位 9
1 passed, 13 deselected in 7.48s
booking.py 第 121 行  ←  test_fresh_process_recovers_booking_after_commit
```

## timeouts

**第 30 页**　情况一　未写入就超时

`uv run --locked demo.py timeouts`

```text
首次请求被拦住，尚未写入
重试回执  0e3c1333-9401-4b2c-82cd-cda48e2b80e9
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位

首次写入  6d1f67d8-4598-4760-bbb6-e5a9154ed90d  |  回执被延迟
重试回执  6d1f67d8-4598-4760-bbb6-e5a9154ed90d
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
2 passed, 12 deselected in 13.00s
```

## bug

**第 31 页**　情况二　写完名单先超时

`uv run --locked demo.py bug`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- store.reserve(confirmation_id)
+ store.reserve(call_id)
$ python -m pytest -q -s --tb=short -k 'test_retry_reserves_one_seat[timeout-after-commit]'
首次写入  47824e93-8610-4c5c-85f2-f768927def7e  |  回执被延迟
重试回执  4cc719c8-fbd9-474b-a8b2-43b8cd864864
确认 1 次  |  工具执行 2 次  |  名单 2 笔  |  剩 8 个位
    assert remaining == 9, "一次确认只能占一个名额"
E   AssertionError: 一次确认只能占一个名额
E   assert 8 == 9
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 13 deselected in 9.60s
```

## fix

**第 34 页**　用返同一条测试，再试写入后超时

`uv run --locked demo.py fix`

```text
首次写入  27b7894f-cae8-4bd8-a56b-7fe5379dd6ed  |  回执被延迟
重试回执  27b7894f-cae8-4bd8-a56b-7fe5379dd6ed
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
1 passed, 13 deselected in 9.51s
```

## report

**第 35 页**　14 个测试，覆盖咗几多报名代码？

`uv run --locked demo.py report`

```text
$ python -m coverage erase
$ python -m coverage run -m pytest -q
14 passed in 35.01s
$ python -m coverage combine -q
$ python -m coverage report -m --fail-under=100
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/__init__.py       0      0      0      0   100%
agent_testing_demo/__main__.py      30      0      2      0   100%
agent_testing_demo/booking.py       66      0     10      0   100%
TOTAL                               96      0     12      0   100%
booking.py 第 121 行  ←  test_fresh_process_recovers_booking_after_commit
```

## wrong

**第 38 页**　仲有 9 个位，点解小林入唔到场？

`uv run --locked demo.py wrong`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- return original_id, False
+ return booking_id, False
$ python -m coverage run -m pytest -q --tb=short
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_booking.py::test_two_processes_submit_the_same_confirmation
FAILED tests/test_booking.py::test_fresh_process_recovers_booking_after_commit
3 failed, 11 passed in 32.95s
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/__init__.py       0      0      0      0   100%
agent_testing_demo/__main__.py      30      0      2      0   100%
agent_testing_demo/booking.py       66      0     10      0   100%
TOTAL                               96      0     12      0   100%
名单 1 笔，剩 9 位。两个编号对唔上。
名单编号  17851192-f5f0-481a-a39b-fe621372c2aa
回执编号  f388fc63-3cfb-493b-bac3-b3a01570e53b
```

## race

**第 46 页**　两个助手一齐报名

`uv run --locked demo.py race`

```text
最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0

同一次确认  |  2 个进程  |  同一个编号  |  报名 1 笔  |  空位 9
2 passed, 12 deselected in 8.21s
```

## refactor

**第 48 页**　下次 AI 改完代码，点知旧问题冇返嚟？

`uv run --locked demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- store.reserve(confirmation_id)
+ store.reserve_seat(confirmation_id)
14 passed in 32.58s
```
