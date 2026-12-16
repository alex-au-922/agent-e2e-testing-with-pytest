# 本机实跑输出节录

[台上提示](../PRESENTER.md) · [逐页讲稿](notes.md) · [PowerPoint](agent-e2e-guangzhou.pptx)

2026 年 12 月 16 日喺本机跑齐 12 段，现场会示范其中 7 段。以下系预演记录。每次回执编号都会变，同一轮入面对就得。每段保留核对结果要睇嘅原始输出，删咗机器路径、进度条同部分重复信息。

[11 book](#book) · [15 words](#words) · [17 model](#model) · [24 gap](#gap) · [25 restart](#restart) · [30 timeouts](#timeouts) · [31 bug](#bug) · [34 fix](#fix) · [35 report](#report) · [38 wrong](#wrong) · [46 race](#race) · [48 refactor](#refactor)

## book

**第 11 页**　人手试一次报名，点写成 pytest 测试？

`uv run --locked demo.py book`

```text
报名回执  68190341-ac5e-4219-913f-d96185329912
独立查表  68190341-ac5e-4219-913f-d96185329912
工具执行 1 次  |  名单 1 笔  |  剩 9 个位  |  编号一致
1 passed, 13 deselected in 8.12s
```

## words

**第 15 页**　Lambda 点样经 Floci 问本机模型？

`uv run --locked demo.py words`

```text
Floci 默认回复  |  冇执行工具  |  冇发回执  |  报名 0 笔  |  空位 10
1 passed, 13 deselected in 4.24s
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
1 passed, 13 deselected in 6.08s
```

## gap

**第 24 页**　边条测试行过「交返原编号」嗰行？

`uv run --locked demo.py gap`

```text
11 passed, 3 deselected in 47.07s
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/__init__.py       0      0      0      0   100%
agent_testing_demo/booking.py       62      1      8      1    97%   63
agent_testing_demo/handler.py       17      0      0      0   100%
TOTAL                               79      1      8      1    98%
未跑到  booking.py 第 63 行  拎返原本嘅编号
```

## restart

**第 25 页**　换个容器重交，编号会唔会变？

`uv run --locked demo.py restart`

```text
容器 9a7dbe458173  |  丢弃回执  |  查表  4e09311f-48b7-46bc-b547-e7feabb444de
容器 060329375efe  |  再交一次  |  回执  4e09311f-48b7-46bc-b547-e7feabb444de
换容器前后  |  报名 1 笔  |  空位 9  |  编号一致
1 passed, 13 deselected in 10.86s
booking.py 第 63 行  |  1 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit
```

## timeouts

**第 30 页**　情况一　未写入就超时

`uv run --locked demo.py timeouts`

```text
首次请求被拦住，尚未写入
重试回执  01039050-02fc-458d-adcf-dbfe66ba5c62
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位

首次写入  5dd496f4-c1d4-4d0d-a6a2-169da165cad9  |  回执被延迟
重试回执  5dd496f4-c1d4-4d0d-a6a2-169da165cad9
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
2 passed, 12 deselected in 16.60s
```

## bug

**第 31 页**　情况二　写完名单先超时

`uv run --locked demo.py bug`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- store.reserve(confirmation_id)
+ store.reserve(call_id)
$ python -m pytest -q -s --tb=short -k 'test_retry_reserves_one_seat[timeout-after-commit]'
首次写入  4821ea83-f1f7-4916-bbc2-0e191e90a6b1  |  回执被延迟
重试回执  776296b3-33e6-4e59-b76f-ef4b4901ee04
确认 1 次  |  工具执行 2 次  |  名单 2 笔  |  剩 8 个位
    assert remaining == 9, "一次确认只能占一个名额"
E   AssertionError: 一次确认只能占一个名额
E   assert 8 == 9
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 13 deselected in 11.07s
```

## fix

**第 34 页**　用返同一条测试，再试写入后超时

`uv run --locked demo.py fix`

```text
首次写入  a73f8721-e390-4227-915c-d2f44d1fc310  |  回执被延迟
重试回执  a73f8721-e390-4227-915c-d2f44d1fc310
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
1 passed, 13 deselected in 10.80s
```

## report

**第 35 页**　14 个测试，覆盖咗几多报名代码？

`uv run --locked demo.py report`

```text
$ python -m coverage erase
$ python -m pytest -q
14 passed in 62.02s (0:01:02)
$ python -m coverage combine -q
$ python -m coverage report -m --fail-under=100
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/__init__.py       0      0      0      0   100%
agent_testing_demo/booking.py       62      0      8      0   100%
agent_testing_demo/handler.py       17      0      0      0   100%
TOTAL                               79      0      8      0   100%
booking.py 第 63 行  |  3 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit
  ←  test_retry_reserves_one_seat[timeout-after-commit]
  ←  test_two_lambdas_submit_the_same_confirmation
```

## wrong

**第 38 页**　仲有 9 个位，点解小林入唔到场？

`uv run --locked demo.py wrong`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- return original_id
+ return booking_id
$ python -m pytest -q --tb=short
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_booking.py::test_two_lambdas_submit_the_same_confirmation
FAILED tests/test_booking.py::test_fresh_lambda_recovers_booking_after_commit
3 failed, 11 passed in 61.94s (0:01:01)
Name                             Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/__init__.py       0      0      0      0   100%
agent_testing_demo/booking.py       62      0      8      0   100%
agent_testing_demo/handler.py       17      0      0      0   100%
TOTAL                               79      0      8      0   100%
名单 1 笔，剩 9 位。两个编号对唔上。
名单编号  336ed466-4aab-4aa1-8b0d-8bc04c1f3446
回执编号  24fc767b-0ebd-49a9-b70c-5c104a0f3cca
```

## race

**第 46 页**　两个助手一齐报名

`uv run --locked demo.py race`

```text
最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0

同一次确认  |  2 个 Lambda  |  同一个编号  |  报名 1 笔  |  空位 9
2 passed, 12 deselected in 14.74s
```

## refactor

**第 48 页**　下次 AI 改完代码，点知旧问题冇返嚟？

`uv run --locked demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- store.reserve(confirmation_id)
+ store.reserve_seat(confirmation_id)
14 passed in 61.75s (0:01:01)
```
