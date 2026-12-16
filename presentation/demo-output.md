# 本机预演记录

Python 3.14 · Floci 2.3.0 · Docker Lambda · Qwen3 1.7B · OpenResty · coverage.py 7.17.3

以下 12 段都係同一轮离线预演嘅终端输出。为咗方便对照，保留实际编号、pytest 结果、覆盖率同时间，省略临时路径、进度同重复嘅错误信息。每次跑嘅编号同时间都会唔同。

[上台提示](../PRESENTER.md) · [逐页讲稿](notes.md)

## book

帮小林报一次名，佢收到嘅报名编号喺名单搵唔搵到？  （第 11 页）

`uv run --locked --offline demo.py book`

```text
小林收到嘅编号  d3f55fee-bd8a-4bde-b63c-26edafcd7093
名单记低嘅编号  d3f55fee-bd8a-4bde-b63c-26edafcd7093
工具执行 1 次  |  名单 1 笔  |  剩 9 个位  |  编号一致
1 passed, 13 deselected in 16.80s
```

## words

Floci 净係回咗句说话，助手会唔会当咗小林报名成功？  （第 17 页）

`uv run --locked --offline demo.py words`

```text
Floci 默认回复  |  冇执行工具  |  冇报名编号  |  冇人报名  |  仲有 10 个位
1 passed, 13 deselected in 13.34s
```

## model

Qwen 话要帮小林留位，咁就报咗名？  （第 17 页）

Qwen 提议用 reserve。呢个测试净係问模型，冇执行工具，所以仲有 10 个位。

`uv run --locked --offline demo.py model`

```text
「我确认报名，帮我留一个位。」
确认报名  |  qwen3-1.7b → toolUse  reserve
「我净系问吓，唔报名。」
净係问吓  |  qwen3-1.7b → 用文字答，冇要求用工具
净係问模型  |  冇执行工具  |  冇人报名  |  仲有 10 个位
1 passed, 13 deselected in 6.10s
```

## gap

今次唔跑重复交表嗰 3 个测试。剩低嗰 11 个有冇试过攞返原本个编号？  （第 24 页）

只跑 11 个，另外 3 个今次冇跑。101 条语句漏咗 1 条，8 个分支结果漏咗 1 个，即係 (100 + 7) / (101 + 8) = 98.17%。红色嗰行负责畀返原本个报名编号。下面 restart 会单独试其中一个情况。

`uv run --locked --offline demo.py gap`

```text
11 passed, 3 deselected in 58.85s
Name              Stmts   Miss Branch BrPart   Cover   Missing
src/__init__.py       0      0      0      0 100.00%
src/agent.py         46      0      4      0 100.00%
src/booking.py       19      1      4      1  91.30%   47
src/handler.py       23      0      0      0 100.00%
src/models.py         7      0      0      0 100.00%
src/settings.py       6      0      0      0 100.00%
TOTAL               101      1      8      1  98.17%
未跑到  booking.py 第 47 行  攞返原本个报名编号
```

## restart

第一次报咗名但收唔到回复，换个 Lambda 再交，个报名编号会唔会变？  （第 25 页）

`uv run --locked --offline demo.py restart`

```text
容器 befb6f91b10a  |  唔睇第一次回复  |  名单上嘅编号  1f24a68f-81ae-4dc6-bc92-86dd643aad97
容器 48989127fce8  |  再交同一份表  |  收到嘅编号  1f24a68f-81ae-4dc6-bc92-86dd643aad97
换咗容器，编号冇变  |  小林只报咗一次名  |  仲有 9 个位
1 passed, 13 deselected in 15.11s
booking.py 第 47 行  |  1 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
```

## timeouts

登记之前同登记之后先至超时，助手再交一次，最后各扣咗几个位？  （第 30 页）

`uv run --locked --offline demo.py timeouts`

```text
第一次交表畀 OpenResty 拦住咗，名单仲係空嘅
再交表收到嘅编号  4b492161-cef4-4edc-9e26-5b8ea734eba3
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
第一次登记嘅编号  e598aa60-e371-43b4-86f8-95ad0ba4062d  |  回复迟咗
再交表收到嘅编号  e598aa60-e371-43b4-86f8-95ad0ba4062d
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
2 passed, 12 deselected in 21.85s
```

## bug

小林只撳过一次确认。助手等唔到回复，再交表会唔会扣多咗个位？  （第 31 页）

第一次登记成功，个回复迟咗。助手再交嗰阵当咗新报名，扣多一个位。所以 pytest 预期剩 9 个位，实际得返 8 个。

`uv run --locked --offline demo.py bug`

```text
- self.store.reserve(self.confirmation_id)
+ self.store.reserve(call_id)
第一次登记嘅编号  77befb54-416a-46ef-aa6e-fd2806ffe317  |  回复迟咗
再交表收到嘅编号  84e4af15-618c-4adf-ab85-7e89c5f05309
确认 1 次  |  工具执行 2 次  |  名单 2 笔  |  剩 8 个位
E   assert 8 == 9
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 13 deselected in 14.88s
今次我特登改错一行，pytest 捉到个错。
```

## fix

助手用返同一份表嘅确认号，再交一次会唔会扣多咗个位？  （第 34 页）

`uv run --locked --offline demo.py fix`

```text
第一次登记嘅编号  d7e1b4fb-fb84-4de7-8a7d-a5bcce96de6c  |  回复迟咗
再交表收到嘅编号  d7e1b4fb-fb84-4de7-8a7d-a5bcce96de6c
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
1 passed, 13 deselected in 15.92s
booking.py 第 47 行  |  1 ctx
  ←  test_retry_reserves_one_seat[timeout-after-commit]
```

## report

14 个测试全部通过，代码覆盖率有 100%，计咗边啲代码？  （第 35 页）

第 47 行旁边嘅 3 ctx 代表有 3 个测试执行过呢行。覆盖率只计 src 嘅 Python 代码。

`uv run --locked --offline demo.py report`

```text
14 passed in 76.68s (0:01:16)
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

小林只报咗一次名，仲有 9 个位。点解佢有门票都入唔到场？  （第 38 页）

第 24 页冇跑嗰 3 个测试，今次全部捉到同一个错。同一份表再交，助手派咗个新编号，名单上面仲係原本嗰个。第 38 页用咗下面两个编号嘅头 8 个字。第 39 页第一句核对剩余空位，结果啱。第二句对编号，先至发现派错飞。

`uv run --locked --offline demo.py wrong`

```text
- return original_id
+ return booking_id
第一次登记嘅编号  3aea0ef1-8a0f-4163-a13d-9b957543598e  |  回复迟咗
再交表收到嘅编号  52a37719-e6fb-4a04-a0a6-bdd8b66464dc
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
容器 f45b690e93ce  |  唔睇第一次回复  |  名单上嘅编号  cf047cf3-ceae-4a0f-acb7-6ddabe71f470
容器 1cb8acdd05c4  |  再交同一份表  |  收到嘅编号  b7067065-ae34-4113-a28d-450cea0a0989
FAILED tests/test_concurrency.py::test_two_lambdas_submit_the_same_confirmation[two-lambdas]
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_recovery.py::test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
3 failed, 11 passed in 77.56s (0:01:17)
Name              Stmts   Miss Branch BrPart    Cover   Missing
src/__init__.py       0      0      0      0  100.00%
src/agent.py         46      0      4      0  100.00%
src/booking.py       19      0      4      0  100.00%
src/handler.py       23      0      0      0  100.00%
src/models.py         7      0      0      0  100.00%
src/settings.py       6      0      0      0  100.00%
TOTAL               101      0      8      0  100.00%
小林只报咗一次名，仲有 9 个位。但佢收到嘅编号同名单对唔上。
名单记低嘅编号  3aea0ef1-8a0f-4163-a13d-9b957543598e
小林收到嘅编号  52a37719-e6fb-4a04-a0a6-bdd8b66464dc
代码覆盖率 100%  |  14 个测试入面，11 个通过，3 个失败。
失败嗰 3 个都试过交同一份表两次。超时再交、换个 Lambda 再交、两边同时交。
今次我特登改错一行，pytest 捉到个错。
```

## race

两个人争最后一个位，同一份表交两次，边种情况会收到两个成功回复？  （单独练习）

`uv run --locked --offline demo.py race`

```text
两个人争最后一个位  |  1 个报到名，另一个冇位  |  满额
同一份表交两次  |  两边都收到同一个编号  |  只登记咗一次  |  仲有 9 个位
2 passed, 12 deselected in 20.30s
```

## refactor

报名程式入面改咗个函数名，原本嗰 14 个测试使唔使改？  （第 40 页）

`uv run --locked --offline demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- self.store.reserve(self.confirmation_id)
+ self.store.reserve_seat(self.confirmation_id)
14 passed in 75.79s (0:01:15)
```
