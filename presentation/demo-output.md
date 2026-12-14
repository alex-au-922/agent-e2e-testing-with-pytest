# 本机实跑输出节录

[台上提示](../PRESENTER.md) · [逐页讲稿](notes.md) · [PowerPoint](agent-e2e-guangzhou.pptx)

2026 年 12 月 15 日喺本机跑齐 12 段，现场会示范其中 7 段。以下系预演记录。每次回执编号都会变，同一轮入面对就得。每段保留核对结果要睇嘅原始输出，删咗机器路径、进度条同部分重复信息。

[12 book](#book) · [17 model](#model) · [18 words](#words) · [27 bug](#bug) · [31 fix](#fix) · [32 timeouts](#timeouts) · [36 restart](#restart) · [41 gap](#gap) · [42 report](#report) · [45 wrong](#wrong) · [48 race](#race) · [51 refactor](#refactor)

## book

**第 12 页**　帮小林报一个位

`uv run --locked demo.py book`

```text
报名回执  d29c26aa-7cbd-4a8a-85fe-4684c97d6b4c
独立查表  d29c26aa-7cbd-4a8a-85fe-4684c97d6b4c
工具执行 1 次  |  名单 1 笔  |  剩 9 个位  |  编号一致
1 passed, 13 deselected in 6.84s
```

## model

**第 17 页**　Demo 2　Qwen 叫人交表，算唔算报咗名？

`uv run --locked demo.py model`

pytest 经 Floci 嘅 Bedrock 接口问本机 Qwen。收到 1 个工具请求，今次唔执行。再直接查表，名单仍然系空嘅。

```text
「我确认报名，帮我留一个位。」
确认报名  |  qwen3-1.7b → toolUse  reserve
「我净系问吓，唔报名。」
只系查询  |  qwen3-1.7b → 文字答复，冇叫工具
净系问模型  |  工具执行 0 次  |  名单 0 笔  |  剩 10 个位
1 passed, 13 deselected in 7.02s
```

## words

**第 18 页**　如果 Floci 冇接到模型呢？

`uv run --locked demo.py words`

```text
Floci 默认回复  |  冇执行工具  |  冇发回执  |  报名 0 笔  |  空位 10
1 passed, 13 deselected in 2.60s
```

## bug

**第 27 页**　等唔到回执，助手又交咗一次表

`uv run --locked demo.py bug`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- store.reserve(confirmation_id)
+ store.reserve(call_id)
$ python -m pytest -q -s --tb=short -k 'test_retry_reserves_one_seat[timeout-after-commit]'
首次写入  725850ae-ccdb-4ca6-b461-cb079f62ccda  |  回执被延迟
重试回执  c79b8314-3f6a-4eca-a85e-4fc5401658e6
确认 1 次  |  工具执行 2 次  |  名单 2 笔  |  剩 8 个位
    assert remaining == 9, "一次确认只能占一个名额"
E   AssertionError: 一次确认只能占一个名额
E   assert 8 == 9
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 13 deselected in 9.48s
```

## fix

**第 31 页**　改好咗，再跑头先嗰个测试

`uv run --locked demo.py fix`

```text
首次写入  b8beab89-4bcc-430d-90c6-6fcf8921c0cf  |  回执被延迟
重试回执  b8beab89-4bcc-430d-90c6-6fcf8921c0cf
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
1 passed, 13 deselected in 9.60s
```

## timeouts

**第 32 页**　换个位置超时，验收嗰几行要唔要改？

`uv run --locked demo.py timeouts`

```text
首次请求被拦住，尚未写入
重试回执  7a53a845-b0de-464c-adf1-b64e22466465
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位

首次写入  9b23954e-3c9b-40f8-8590-6d0acdc32589  |  回执被延迟
重试回执  9b23954e-3c9b-40f8-8590-6d0acdc32589
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
2 passed, 12 deselected in 13.73s
```

## restart

**第 36 页**　关咗个程式，再攞返张回执

`uv run --locked demo.py restart`

```text
程序中断  |  没收到回执  |  查表  2e201cce-f3dc-4cc7-b5b9-f465f08c69e6
重新启动  |  收到原编号  |  回执  2e201cce-f3dc-4cc7-b5b9-f465f08c69e6
重启前后  |  报名 1 笔    |  空位 9
1 passed, 13 deselected in 7.14s
booking.py 第 121 行  ←  test_fresh_process_recovers_booking_after_commit
```

## gap

**第 41 页**　13 个测试都过晒，仲漏咗啲乜？

`uv run --locked demo.py gap`

```text
13 passed, 1 deselected in 36.89s
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py       66      1     10      1    97%   121
TOTAL                               96      1     12      1    98%
未跑到  booking.py 第 121 行  写入后立即退出
```

## report

**第 42 页**　Demo 6　加返个测试，第 121 行仲红唔红？

`uv run --locked demo.py report`

```text
$ python -m coverage erase
$ python -m coverage run -m pytest -q
14 passed in 32.15s
$ python -m coverage combine -q
$ python -m coverage report -m --fail-under=100
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py       66      0     10      0   100%
TOTAL                               96      0     12      0   100%
booking.py 第 121 行  ←  test_fresh_process_recovers_booking_after_commit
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
3 failed, 11 passed in 30.75s
$ python -m coverage combine -q
$ python -m coverage report -m
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py       66      0     10      0   100%
TOTAL                               96      0     12      0   100%
```

## race

**第 48 页**　交咗两次表，应该派几张回执？

`uv run --locked demo.py race`

```text
最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0

同一次确认  |  2 个进程  |  同一个编号  |  报名 1 笔  |  空位 9
2 passed, 12 deselected in 9.14s
```

## refactor

**第 51 页**　Demo 7　入面改咗名，测试要改几行？

`uv run --locked demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- store.reserve(confirmation_id)
+ store.reserve_seat(confirmation_id)
14 passed in 33.11s
```
