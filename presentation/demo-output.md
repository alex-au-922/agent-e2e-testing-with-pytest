# 本机预演记录

第 18 同 28 页只睇 code。现场净係第 37 页跑 [fix](#fix)，按一次 Enter 就得。其余段落留畀彩排同答问。

Python 3.14 · Floci 2.3.0 · Docker Lambda · Qwen3 1.7B · OpenResty · coverage.py 7.17.3

呢 13 段喺同一次 `uv run --locked --offline stage.py --all` 预演跑过。以下节录终端输出，保留实际编号、结果同时间，省略临时路径、进度同重复嘅错误信息。每次跑嘅编号同时间都会唔同。`bug` 同 `wrong` 都係特登改错，呢度保留埋 pytest 点样捉到个错。

[上台提示](../PRESENTER.md) · [逐页讲稿](notes.md) · [验飞同退飞](#tickets)

## book

帮小林报一次名，佢收到嘅报名编号喺名单搵唔搵到？  （第 11 页）

`uv run --locked --offline demo.py book`

```text
小林收到嘅编号  fd5a8f1a-aed8-4770-8875-878345ccccbc
名单记低嘅编号  fd5a8f1a-aed8-4770-8875-878345ccccbc
工具执行 1 次  |  名单 1 笔  |  剩 9 个位  |  编号一致
1 passed, 19 deselected in 11.99s
```

## words

Floci 净係回咗句说话，助手会唔会当咗小林报名成功？  （第 19 页）

`uv run --locked --offline demo.py words`

```text
1 passed, 19 deselected in 12.62s
```

## model

Qwen 话要帮小林留位，咁就报咗名？  （第 19 页）

`uv run --locked --offline demo.py model`

```text
「我确认报名，帮我留一个位。」
确认报名  |  qwen3-1.7b → toolUse  reserve
「我净系问吓，唔报名。」
净係问吓  |  qwen3-1.7b → 用文字答，冇要求用工具
净係问模型  |  冇执行工具  |  冇人报名  |  仲有 10 个位
1 passed, 19 deselected in 6.45s
```

呢段净係睇模型嘅选择。Strands 叫咗工具，报名程式先会去登记扣位。

## gap

17 个测试过晒。交多次同一份表，攞唔攞得返原本个编号？  （第 26 页）

`uv run --locked --offline demo.py gap`

```text
17 passed, 3 deselected in 73.81s (0:01:13)
Name              Stmts   Miss Branch BrPart   Cover   Missing
src/__init__.py       0      0      0      0 100.00%
src/agent.py         31      0      2      0 100.00%
src/booking.py       62      2     10      1  95.83%   98-99
src/errors.py         4      0      0      0 100.00%
src/handler.py       32      0      6      0 100.00%
src/models.py        17      0      0      0 100.00%
src/settings.py       6      0      0      0 100.00%
TOTAL               152      2     18      1  98.24%
未跑到  booking.py 第 99 行  攞返原本个报名编号
```

刻意唔跑 3 个会攞返旧编号嘅测试。第 98、99 行同一个分支结果未试过，167 ÷ 170 得 98.24%。

## restart

第一次报咗名但收唔到回复，换个 Lambda 再交，个报名编号会唔会变？  （第 27 页）

`uv run --locked --offline demo.py restart`

```text
容器 db1f4fcd058c  |  唔睇第一次回复  |  名单上嘅编号  99c07a8d-9166-43ee-bab3-29cb6d986d7f
容器 63296724b224  |  再交同一份表  |  收到嘅编号  99c07a8d-9166-43ee-bab3-29cb6d986d7f
换咗容器，编号冇变  |  小林只报咗一次名  |  仲有 9 个位
1 passed, 19 deselected in 20.22s
booking.py 第 99 行  |  1 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
```

## timeouts

登记之前同登记之后先至超时，助手再交一次，最后各扣咗几个位？  （第 33 页）

`uv run --locked --offline demo.py timeouts`

```text
第一次交表畀 OpenResty 拦住咗，名单仲係空嘅
再交表收到嘅编号  2ed67de8-6b0b-4d51-9f12-260311e64c51
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
第一次登记嘅编号  46dbd77a-0067-408f-9cd7-b3019a86c231  |  回复迟咗
再交表收到嘅编号  46dbd77a-0067-408f-9cd7-b3019a86c231
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
2 passed, 18 deselected in 27.60s
```

## bug

小林只撳过一次确认。助手等唔到回复，再交表会唔会扣多咗个位？  （第 34 页）

`uv run --locked --offline demo.py bug`

```text
- self.store.reserve(self.confirmation_id)
+ self.store.reserve(self._call_ids[-1])
第一次登记嘅编号  592143fc-ea86-4520-833b-28e1caae30f3  |  回复迟咗
再交表收到嘅编号  a3d56a56-6464-49f6-993d-61088aa27a32
确认 1 次  |  工具执行 2 次  |  名单 2 笔  |  剩 8 个位
E   AssertionError: 一次确认只能占一个名额
E   assert 8 == 9
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 19 deselected in 17.03s
```

今次用每次都会变嘅工具调用编号。交多次同一份表，名单多咗一笔，空位跌到 8。独立跑嘅退出码係 1。

## fix

助手用返同一份表嘅确认号，再交一次会唔会扣多咗个位？  （第 37 页）

`uv run --locked --offline demo.py fix`

```text
第一次登记嘅编号  713db670-4013-4e16-9f49-38681c2d8978  |  回复迟咗
再交表收到嘅编号  713db670-4013-4e16-9f49-38681c2d8978
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
1 passed, 19 deselected in 14.84s
booking.py 第 99 行  |  1 ctx
  ←  test_retry_reserves_one_seat[timeout-after-commit]
```

改返用同一份报名表嘅确认号。就算工具执行两次，查返名单都只有一笔。

## report

20 个测试全部通过，代码覆盖率有 100%，计咗边啲代码？  （第 38 页）

`uv run --locked --offline demo.py report`

```text
20 passed in 96.01s (0:01:36)
Name              Stmts   Miss Branch BrPart    Cover   Missing
src/__init__.py       0      0      0      0  100.00%
src/agent.py         31      0      2      0  100.00%
src/booking.py       62      0     10      0  100.00%
src/errors.py         4      0      0      0  100.00%
src/handler.py       32      0      6      0  100.00%
src/models.py        17      0      0      0  100.00%
src/settings.py       6      0      0      0  100.00%
TOTAL               152      0     18      0  100.00%
booking.py 第 99 行  |  3 ctx
  ←  test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
  ←  test_retry_reserves_one_seat[timeout-after-commit]
  ←  test_two_lambdas_submit_the_same_confirmation[two-lambdas]
```

## wrong

小林只报咗一次名，仲有 9 个位。点解佢有门票都入唔到场？  （第 41 页）

`uv run --locked --offline demo.py wrong`

```text
- return original_id
+ return booking_id
E   AssertionError: 名单 1 笔，剩 9 位。名单编号 66675d3b-6a76-49c9-a3cd-cb65273f992d，回执编号 12f4fa9f-3e11-4aaa-b76f-c626f620f757
第一次登记嘅编号  66675d3b-6a76-49c9-a3cd-cb65273f992d  |  回复迟咗
再交表收到嘅编号  12f4fa9f-3e11-4aaa-b76f-c626f620f757
确认 1 次  |  工具执行 2 次  |  名单 1 笔  |  剩 9 个位
FAILED tests/test_concurrency.py::test_two_lambdas_submit_the_same_confirmation[two-lambdas]
FAILED tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_recovery.py::test_fresh_lambda_recovers_booking_after_commit[two-lambdas]
3 failed, 17 passed in 91.31s (0:01:31)
TOTAL               152      0     18      0  100.00%
```

呢轮第 41 页放大咗写入后超时嗰个例子。名单记住 `66675d3b…`，小林收到 `12f4fa9f…`。全部语句同分支都有执行，仍然有三个测试捉到派错编号。独立跑嘅退出码係 1。

## tickets

入场扫两次，退飞又撳两次，个系统会点处理？  （第 43 页）

`uv run --locked --offline demo.py tickets`

```text
门口对唔到编号  |  唔放行
小林出示返原本张飞  |  编号 fad4d724-9b15-495b-95c2-1fe3f367ebdf  |  入到场
同一张飞再扫  |  唔放行  |  入咗场就唔退得  |  仲有 9 个位
原本有 10 个位  |  小林报咗名  |  剩返 9 个位
第 1 次收到取消请求  |  查返名单  |  有 10 个位
第 2 次收到取消请求  |  查返名单  |  有 10 个位
旧飞入唔到场  |  旧表迟咗送到都冇再扣位
同时验飞同退飞  |  只有 check_in 成功  |  剩返 9 个位
3 passed, 17 deselected in 22.17s
```

三次都各自由十个空位开始。最后一次验飞先成功。如果退飞先成功，应该见到 `cancel` 同 10 个空位。两边同时成功就要报错。

## race

两个人争最后一个位，同一份表交两次，边种情况会收到两个成功回复？  （单独练习）

`uv run --locked --offline demo.py race`

```text
两个人争最后一个位  |  1 个报到名，另一个冇位  |  满额
同一份表交两次  |  两边都收到同一个编号  |  最后一个位只扣咗一次
2 passed, 18 deselected in 18.65s
```

## refactor

报名程式入面改咗个函数名，原本嗰 20 个测试使唔使改？  （第 45 页）

`uv run --locked --offline demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- self.store.reserve(self.confirmation_id)
+ self.store.reserve_seat(self.confirmation_id)
20 passed in 95.10s (0:01:35)
```

今次只改储存报名嘅方法名同调用嗰行。测试同报名接口都冇改。
