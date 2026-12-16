# 本机实跑记录

Python 3.14 · Floci 2.3.0 · Docker Lambda · Qwen3 1.7B · OpenResty · coverage.py 7.17.3

以下系同一轮 12 段预演嘅终端节录。保留实际编号、断言同 pytest 计时，略去临时路径、进度同重复堆栈。机器同缓存会影响时间。

[上台提示](../PRESENTER.md) · [逐页讲稿](notes.md)

## book

由报名入口试一次。回执同名单嘅编号对唔对得上？  （第 11 页）

`uv run --locked --offline demo.py book`

```text
报名回执  030bc4f2-6d94-4898-ae71-6835a1308ee3
独立查表  030bc4f2-6d94-4898-ae71-6835a1308ee3
工具执行 1 次  |  名单 1 笔  |  剩 9 个位  |  编号一致
1 passed, 13 deselected in 12.42s
```

## words

Floci 净系回固定文字，个助手会唔会派飞？  （第 17 页）

`uv run --locked --offline demo.py words`

```text
Floci 默认回复  |  冇执行工具  |  冇发回执  |  报名 0 笔  |  空位 10
1 passed, 13 deselected in 12.53s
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
1 passed, 13 deselected in 10.68s
```

## gap

抽起三条重复交表嘅测试，边行代码冇人试过？  （第 24 页）

`uv run --locked --offline demo.py gap`

```text
11 passed, 3 deselected in 59.31s
Name              Stmts   Miss Branch BrPart   Cover   Missing
src/__init__.py       0      0      0      0 100.00%
src/agent.py         46      0      4      0 100.00%
src/booking.py       19      1      4      1  91.30%   47
src/handler.py       23      0      0      0 100.00%
src/models.py         7      0      0      0 100.00%
src/settings.py       6      0      0      0 100.00%
TOTAL               101      1      8      1  98.17%
未跑到  booking.py 第 47 行  拎返原本嘅编号
```

## restart

唔睇第一次嘅回执，换个 Lambda 再交。拎唔拎得返原本个编号？  （第 25 页）

`uv run --locked --offline demo.py restart`

```text
容器 822d5815ebea  |  丢弃回执  |  查表  26bc7ac8-c3e1-4677-b794-32921cb3b55e
容器 3bca0ce2e502  |  再交一次  |  回执  26bc7ac8-c3e1-4677-b794-32921cb3b55e
换容器前后  |  报名 1 笔  |  空位 9  |  编号一致
1 passed, 13 deselected in 16.35s
booking.py 第 47 行  |  1 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
```

## timeouts

写入之前同之后超时，重试要做嘅嘢有咩分别？  （第 30 页）

`uv run --locked --offline demo.py timeouts`

```text
首次请求被拦住，尚未写入
重试回执  f7b08446-d851-4d08-8934-9e8957d92cc5
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
首次写入  cdc83a51-deae-4a3c-be0b-c1c64a8b4199  |  回执被延迟
重试回执  cdc83a51-deae-4a3c-be0b-c1c64a8b4199
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
2 passed, 12 deselected in 22.80s
```

## bug

客户只确认过一次。叫助手再试，会唔会扣多一个位？  （第 31 页）

`uv run --locked --offline demo.py bug`

```text
- self.store.reserve(self.confirmation_id)
+ self.store.reserve(call_id)
首次写入  389e738c-e019-444b-8d23-3e0c54331f89  |  回执被延迟
重试回执  7ba143f2-e74e-4de9-ad07-6c76a03a8950
确认 1 次  |  工具执行 2 次  |  名单 2 笔  |  剩 8 个位
E   assert 8 == 9
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 13 deselected in 17.30s
今次特登改错一行，pytest 捉到个错。
```

## fix

用返同一个确认号。试两次，最后扣咗几个位？  （第 34 页）

`uv run --locked --offline demo.py fix`

```text
首次写入  7a13146e-4f66-4c11-bdc8-d404de43f242  |  回执被延迟
重试回执  7a13146e-4f66-4c11-bdc8-d404de43f242
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
1 passed, 13 deselected in 15.50s
booking.py 第 47 行  |  1 ctx
  ←  test_retry_reserves_one_seat[timeout-after-commit]
```

## report

14 个测试跑完，100% 计紧边啲代码？  （第 35 页）

`uv run --locked --offline demo.py report`

```text
14 passed in 74.67s (0:01:14)
Name              Stmts   Miss Branch BrPart    Cover   Missing
src/__init__.py       0      0      0      0  100.00%
src/agent.py         46      0      4      0  100.00%
src/booking.py       19      0      4      0  100.00%
src/handler.py       23      0      0      0  100.00%
src/models.py         7      0      0      0  100.00%
src/settings.py       6      0      0      0  100.00%
TOTAL               101      0      8      0  100.00%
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
首次写入  c5b2af61-613a-4d3c-a886-6a6fc6ce6cc4  |  回执被延迟
重试回执  b2bfb2c6-f0b9-4596-b5aa-333cf4f1c898
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
容器 49523eb21acd  |  丢弃回执  |  查表  7d32f2e8-c2c7-417b-a7a5-48661f0caef1
容器 4ab9b8dee861  |  再交一次  |  回执  72a2de76-dafa-45ab-811f-fb15a88be5c7
FAILED tests/test_concurrency.py::test_two_lambdas_submit_the_same_confirmation[two-lambdas]
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_recovery.py::test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
3 failed, 11 passed in 75.57s (0:01:15)
Name              Stmts   Miss Branch BrPart    Cover   Missing
src/__init__.py       0      0      0      0  100.00%
src/agent.py         46      0      4      0  100.00%
src/booking.py       19      0      4      0  100.00%
src/handler.py       23      0      0      0  100.00%
src/models.py         7      0      0      0  100.00%
src/settings.py       6      0      0      0  100.00%
TOTAL               101      0      8      0  100.00%
名单 1 笔，剩 9 位。两个编号对唔上。
名单编号  c5b2af61-613a-4d3c-a886-6a6fc6ce6cc4
回执编号  b2bfb2c6-f0b9-4596-b5aa-333cf4f1c898
今次特登改错一行，pytest 捉到个错。
```

## race

两个人争最后一位，同一个人交两次表，有咩分别？  （第 46 页）

`uv run --locked --offline demo.py race`

```text
最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0
同一次确认  |  2 个 Lambda  |  同一个编号  |  报名 1 笔  |  空位 9
2 passed, 12 deselected in 20.94s
```

## refactor

改咗里面个方法名，原本 14 个测试要改几多？  （第 48 页）

`uv run --locked --offline demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- self.store.reserve(self.confirmation_id)
+ self.store.reserve_seat(self.confirmation_id)
14 passed in 75.87s (0:01:15)
```
