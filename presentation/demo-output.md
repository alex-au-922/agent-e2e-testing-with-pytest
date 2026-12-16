# 本机实跑记录

Python 3.14 · Floci 2.3.0 · Docker Lambda · Qwen3 1.7B · OpenResty · coverage.py 7.17.3

以下系同一轮 12 段预演嘅终端节录。保留实际编号、断言同 pytest 计时，略去临时路径、进度同重复堆栈。机器同缓存会影响时间。

[上台提示](../PRESENTER.md) · [逐页讲稿](notes.md)

## book

由报名入口试一次。回执同名单嘅编号对唔对得上？  （第 11 页）

`uv run --locked --offline demo.py book`

```text
报名回执  baa7f459-70a9-411b-be84-f5f024f4d1e4
独立查表  baa7f459-70a9-411b-be84-f5f024f4d1e4
工具执行 1 次  |  名单 1 笔  |  剩 9 个位  |  编号一致
1 passed, 13 deselected in 12.98s
```

## words

Floci 净系回固定文字，个助手会唔会派飞？  （第 17 页）

`uv run --locked --offline demo.py words`

```text
Floci 默认回复  |  冇执行工具  |  冇发回执  |  报名 0 笔  |  空位 10
1 passed, 13 deselected in 12.34s
```

## model

Qwen 要求交表，张名单就一定有小林？  （第 17 页）

`uv run --locked --offline demo.py model`

```text
「我确认报名，帮我留一个位。」
确认报名  |  qwen3-1.7b → toolUse  reserve
「我净系问吓，唔报名。」
只系查询  |  qwen3-1.7b → 文字答复，冇叫工具
净系问模型  |  工具执行 0 次  |  名单 0 笔  |  剩 10 个位
1 passed, 13 deselected in 6.65s
```

## gap

抽起三条重复交表嘅测试，边行代码冇人试过？  （第 24 页）

`uv run --locked --offline demo.py gap`

```text
11 passed, 3 deselected in 57.06s
Name              Stmts   Miss Branch BrPart   Cover   Missing
src/__init__.py       0      0      0      0 100.00%
src/agent.py         47      0      4      0 100.00%
src/booking.py       19      1      4      1  91.30%   47
src/handler.py       19      0      0      0 100.00%
src/settings.py       6      0      0      0 100.00%
TOTAL                91      1      8      1  97.98%
未跑到  booking.py 第 47 行  拎返原本嘅编号
```

## restart

唔睇第一次嘅回执，换个 Lambda 再交。拎唔拎得返原本个编号？  （第 25 页）

`uv run --locked --offline demo.py restart`

```text
容器 ddb1a4e466cf  |  丢弃回执  |  查表  cfa749c8-c121-44ed-9af4-7920acca043c
容器 adbe2ca05b85  |  再交一次  |  回执  cfa749c8-c121-44ed-9af4-7920acca043c
换容器前后  |  报名 1 笔  |  空位 9  |  编号一致
1 passed, 13 deselected in 15.48s
booking.py 第 47 行  |  1 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
```

## timeouts

写入之前同之后超时，重试要做嘅嘢有咩分别？  （第 30 页）

`uv run --locked --offline demo.py timeouts`

```text
首次请求被拦住，尚未写入
重试回执  1b6e1beb-f39d-4777-b599-ba5aa9c5852b
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
首次写入  5f1dabc1-919c-4ee6-8061-34f74c2d3c16  |  回执被延迟
重试回执  5f1dabc1-919c-4ee6-8061-34f74c2d3c16
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
2 passed, 12 deselected in 21.38s
```

## bug

客户只确认过一次。叫助手再试，会唔会扣多一个位？  （第 31 页）

`uv run --locked --offline demo.py bug`

```text
- self.store.reserve(self.confirmation_id)
+ self.store.reserve(call_id)
首次写入  32552945-513f-49be-a27b-7e2f9173c599  |  回执被延迟
重试回执  2dbd8b4c-8bc2-4123-80df-7a35772a50a1
确认 1 次  |  工具执行 2 次  |  名单 2 笔  |  剩 8 个位
E   assert 8 == 9
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 13 deselected in 15.54s
今次特登改错一行，pytest 捉到个错。
```

## fix

用返同一个确认号。试两次，最后扣咗几个位？  （第 34 页）

`uv run --locked --offline demo.py fix`

```text
首次写入  0f482aef-e746-4668-a5f1-2dbb7399afa7  |  回执被延迟
重试回执  0f482aef-e746-4668-a5f1-2dbb7399afa7
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
1 passed, 13 deselected in 15.51s
booking.py 第 47 行  |  1 ctx
  ←  test_retry_reserves_one_seat[timeout-after-commit]
```

## report

14 个测试跑完，100% 计紧边啲代码？  （第 35 页）

`uv run --locked --offline demo.py report`

```text
14 passed in 71.50s (0:01:11)
Name              Stmts   Miss Branch BrPart    Cover   Missing
src/__init__.py       0      0      0      0  100.00%
src/agent.py         47      0      4      0  100.00%
src/booking.py       19      0      4      0  100.00%
src/handler.py       19      0      0      0  100.00%
src/settings.py       6      0      0      0  100.00%
TOTAL                91      0      8      0  100.00%
booking.py 第 47 行  |  3 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
  ←  test_retry_reserves_one_seat[timeout-after-commit]
  ←  test_two_lambdas_submit_the_same_confirmation[two-lambdas]
```

## wrong

名单得一笔，仲有 9 位。点解小林张飞喺门口对唔到号？  （第 38 页）

`uv run --locked --offline demo.py wrong`

```text
- return original_id
+ return booking_id
首次写入  53e77818-80c4-4f54-bcba-3186b74babcf  |  回执被延迟
重试回执  2b997c0b-492c-4878-9f60-c6b360849250
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
容器 927ffe2d4ff6  |  丢弃回执  |  查表  e2c74d6b-38ae-4357-91e7-bf711fcd0306
容器 c51fca473ddd  |  再交一次  |  回执  eec76212-ab13-4c6a-9031-5e8f36e69f94
FAILED tests/test_concurrency.py::test_two_lambdas_submit_the_same_confirmation[two-lambdas]
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_recovery.py::test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
3 failed, 11 passed in 70.69s (0:01:10)
Name              Stmts   Miss Branch BrPart    Cover   Missing
src/__init__.py       0      0      0      0  100.00%
src/agent.py         47      0      4      0  100.00%
src/booking.py       19      0      4      0  100.00%
src/handler.py       19      0      0      0  100.00%
src/settings.py       6      0      0      0  100.00%
TOTAL                91      0      8      0  100.00%
名单 1 笔，剩 9 位。两个编号对唔上。
名单编号  53e77818-80c4-4f54-bcba-3186b74babcf
回执编号  2b997c0b-492c-4878-9f60-c6b360849250
今次特登改错一行，pytest 捉到个错。
```

## race

两个人争最后一位，同一个人交两次表，有咩分别？  （第 46 页）

`uv run --locked --offline demo.py race`

```text
最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0
同一次确认  |  2 个 Lambda  |  同一个编号  |  报名 1 笔  |  空位 9
2 passed, 12 deselected in 19.56s
```

## refactor

改咗里面个方法名，原本 14 个测试要改几多？  （第 48 页）

`uv run --locked --offline demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- self.store.reserve(self.confirmation_id)
+ self.store.reserve_seat(self.confirmation_id)
14 passed in 73.35s (0:01:13)
```
