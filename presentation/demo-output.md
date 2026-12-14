# 本机实跑输出节录

[台上提示](../PRESENTER.md) · [逐页讲稿](notes.md) · [PowerPoint](agent-e2e-guangzhou.pptx)

2026 年 12 月 14 日预演留底。呢度系实跑记录，唔系现场画面。每次回执编号都会变，同一轮入面对就得。每段保留核对结果要睇嘅原始输出，删咗机器路径、进度条同部分重复信息。

以下用 PowerPoint 编辑画面嘅原页码。现场跑 `book`、`bug`、`fix`、`restart`、`report`、`refactor` 六段。其余结果预先留低，方便对照同答问。

[12 book](#book) · [16 words](#words) · [25 bug](#bug) · [29 fix](#fix) · [30 timeouts](#timeouts) · [34 restart](#restart) · [39 gap](#gap) · [40 report](#report) · [43 wrong](#wrong) · [46 race](#race) · [49 refactor](#refactor)

## book

**第 12 页**　帮小林报一个位

`uv run --locked demo.py book`

```text
报名回执  60f1596b-e9a2-457d-b602-783472a1ac7b
独立查表  60f1596b-e9a2-457d-b602-783472a1ac7b
报名 1 笔  |  空位 10 → 9  |  编号一致
1 passed, 20 deselected in 4.43s
```

## words

**第 16 页**　如果模型净系讲句「帮你报咗」呢？

`uv run --locked demo.py words`

```text
模型只说已确认  |  应用拒绝发回执  |  报名 0 笔  |  空位 10
1 passed, 20 deselected in 1.98s
```

## bug

**第 25 页**　等唔到回执，助手又交咗一次表

`uv run --locked demo.py bug`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- store.reserve(confirmation_id)
+ store.reserve(call_id)
$ python -m pytest -q -s --tb=short -k 'test_retry_reserves_one_seat[timeout-after-commit]'
首次写入  b8fd684d-44e8-428b-8ae3-5f30f5cf4aea  |  回执被延迟
重试回执  390cb039-a5b5-4a9b-9012-5fecc7055f3c
确认 1 次  |  工具执行 2 次  |  报名 2 笔  |  空位 10 → 8
    assert remaining == 9, "一次确认只能占一个名额"
E   AssertionError: 一次确认只能占一个名额
E   assert 8 == 9
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
1 failed, 20 deselected in 5.96s
```

## fix

**第 29 页**　改好咗，再跑头先嗰个测试

`uv run --locked demo.py fix`

```text
首次写入  109ac069-2bb9-4ea7-b02d-92fd2942d908  |  回执被延迟
重试回执  109ac069-2bb9-4ea7-b02d-92fd2942d908
确认 1 次  |  工具执行 2 次  |  报名 1 笔  |  空位 10 → 9
1 passed, 20 deselected in 4.89s
```

## timeouts

**第 30 页**　换个位置超时，验收嗰几行要唔要改？

`uv run --locked demo.py timeouts`

```text
首次请求被拦住，尚未写入
重试回执  482934b2-8512-4b39-adc1-8d1ada7e49cb
确认 1 次  |  工具执行 2 次  |  报名 1 笔  |  空位 10 → 9
首次写入  b07382f9-b106-4e9d-a532-1c12cf615bf8  |  回执被延迟
重试回执  b07382f9-b106-4e9d-a532-1c12cf615bf8
确认 1 次  |  工具执行 2 次  |  报名 1 笔  |  空位 10 → 9
2 passed, 19 deselected in 8.79s
```

## restart

**第 34 页**　关咗个程式，再攞返张回执

`uv run --locked demo.py restart`

```text
程序中断  |  没收到回执  |  查表  2baf5348-0ff7-4b4d-ab0b-d68d361b6733
重新启动  |  收到原编号  |  回执  2baf5348-0ff7-4b4d-ab0b-d68d361b6733
重启前后  |  报名 1 笔    |  空位 9
1 passed, 20 deselected in 2.96s
booking.py 第 97 行  ←  test_fresh_process_recovers_booking_after_commit
```

## gap

**第 39 页**　20 个测试都过晒，仲漏咗啲乜？

`uv run --locked demo.py gap`

```text
20 passed, 1 deselected in 13.05s
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py             47      1      8      1    96%   97
TOTAL                                    120      1     24      1    99%
未跑到  booking.py 第 97 行  写入后立即退出
```

## report

**第 40 页**　Demo 5　加返个测试，第 97 行仲红唔红？

`uv run --locked demo.py report`

```text
$ python -m coverage erase
$ python -m coverage run -m pytest -q
21 passed in 14.21s
$ python -m coverage combine -q
$ python -m coverage report -m --fail-under=100
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py             47      0      8      0   100%
TOTAL                                    120      0     24      0   100%
booking.py 第 97 行  ←  test_fresh_process_recovers_booking_after_commit
```

## wrong

**第 43 页**　派错回执，再跑同一批测试

`uv run --locked demo.py wrong`

呢个系特登改错一行嘅副本。以下报错系预期结果。

```text
- return original_id, False
+ return booking_id, False
$ python -m coverage run -m pytest -q --tb=no
FAILED tests/test_booking.py::test_retry_reserves_one_seat[timeout-after-commit]
FAILED tests/test_booking.py::test_two_processes_submit_the_same_confirmation
FAILED tests/test_booking.py::test_fresh_process_recovers_booking_after_commit
3 failed, 18 passed in 14.04s
$ python -m coverage combine -q
$ python -m coverage report -m
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
agent_testing_demo/booking.py             47      0      8      0   100%
TOTAL                                    120      0     24      0   100%
```

## race

**第 46 页**　交咗两次表，应该派几张回执？

`uv run --locked demo.py race`

```text
最后 1 个名额  |  2 人申请  |  1 人成功  |  1 人被拒  |  空位 0
同一次确认  |  2 个进程  |  同一个编号  |  报名 1 笔  |  空位 9
2 passed, 19 deselected in 3.26s
```

## refactor

**第 49 页**　Demo 6　入面改咗名，测试要改几行？

`uv run --locked demo.py refactor`

```text
- def reserve(self,
+ def reserve_seat(self,
- store.reserve(confirmation_id)
+ store.reserve_seat(confirmation_id)
21 passed in 13.79s
```
