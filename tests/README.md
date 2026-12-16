# 由交表试到查名单

先睇 [test_booking.py](test_booking.py) 第一个测试。帮小林交一份已确认嘅报名表，记低佢收到嘅编号，再自己去对名单同空位。测试唔 import `src`，亦唔会直接叫 handler。改名例子用同一批测试验收。

## 试一条，再跑晒成套

```sh
mise run test -- -q -s 'tests/test_recovery.py::test_retry_reserves_one_seat[timeout-after-commit]'
mise run
```

第一条只试写入成功、收唔到回复。先对首次写入编号同再交表收到嘅编号，再睇名单得一笔，仲有 9 个位。第二条行晒全套，要求 `src` 语句同分支结果都去到 100%。两个指令都会更新 `output/htmlcov/index.html`。演讲要保留唔同场景嘅报告就用 `demo.py`。

## 边啲嘢可以共用？

[conftest.py](conftest.py) 用 `pytest_plugins` 明列六个模块。要查一条测试准备咗啲乜，行 `uv run --locked pytest --setup-plan -k test_one_confirmation_takes_one_seat`。只睇计划唔会开服务。

| 几时准备 | 由边度负责 | 测试会攞到乜 |
| --- | --- | --- |
| 每轮 pytest | [docker.py](fixtures/docker.py) | 独立网络、今轮名称同 Docker 客户端 |
| 每轮有需要时 | [bedrock.py](fixtures/bedrock.py) | 核过摘要嘅 Qwen 权重、llama.cpp 容器、模型名同内部地址 |
| 每轮 pytest | [floci.py](fixtures/floci.py) | Floci 容器、主机同容器地址、只连本机嘅 SDK 客户端 |
| 镜像每轮一次，代理每条一次 | [proxy.py](fixtures/proxy.py) | 默认放行嘅 `fault.lua` 路径、OpenResty 容器同地址 |
| 每条测试 | [dynamodb.py](fixtures/dynamodb.py) | 一张新表，`seats` 默认 10。满额填 0，争最后一位填 1 |
| 镜像每轮一次，函数每条独立 | [lambdas.py](fixtures/lambdas.py) | `booking_function` 畀一个 ARN。要两个就传 `function_count=2`，用 `booking_functions` |

每个 fixture 自己开资源、交出值、负责收尾。测试直接用值，无需手动管理部署对象。写故障嘅测试会先改自己嗰份 Lua，重启自己个代理，等 `/health` 回 200 先交表。用完就删，唔会影响下一条。

Docker 可以将两个 tag 指向同一个镜像 ID，Testcontainers 收尾时按 ID 删除镜像。构建 Lambda 同 OpenResty 嗰阵加上 `pytest.session` 标签，每轮就有独立嘅镜像 ID。喺两份仓库同时跑 `uv run --locked demo.py report` 同 `uv run --locked demo.py prepare`，先跑完嗰边清理完，另一边都应该可以继续跑完。

## 14 条测试分别验乜？

| 档案 | 数目 | 如果做错会见到乜 |
| --- | ---: | --- |
| [test_booking.py](test_booking.py) | 3 | 一次扣多位、两份独立申请共用一个编号，或者满额照发飞 |
| [test_recovery.py](test_recovery.py) | 4 | 写入前或后超时都可能派错飞，连续超时仲话成功，换容器重交又开多一单 |
| [test_concurrency.py](test_concurrency.py) | 2 | 最后一个位畀咗两个人、畀错人，或者同一份申请入两次名单 |
| [test_validation.py](test_validation.py) | 3 | 空确认号、试图由表格改服务设置，或者数据库编号格式坏咗都照话报名成功 |
| [test_model.py](test_model.py) | 1 | 经 Bedrock Converse 问本机 Qwen，确认报名同净係问吓要分得开。冇执行工具，名单保持空白 |
| [test_stub.py](test_stub.py) | 1 | 另一个 Floci 默认只回文字。冇工具结果就唔可以当报名成功 |

## 点知 Lambda 入面行过边几行？

1. `lambda_image` 用同一份 `src` 构建镜像。`coverage run` 包住 `awslambdaric`，后者接收请求、执行 `src.handler.handle`。
2. `test_function_name` 取 `request.node.name`，参数值跟埋入去。开函数时将佢放入 `COVERAGE_CONTEXT`。一条测试开两个容器都用同一个名。
3. 函数收尾时，pytest 经 Docker 发 `SIGUSR1`，等 coverage.py 写完 `/tmp/coverage/`，复制返 `output/coverage/`，然后先删除函数。
4. `coverage combine` 合并数据。`pyproject.toml` 用相对路径同 `show_contexts`，所以报告可以对返工作目录下嘅 `src`。`mise run` 连语句同分支一齐计，少过 100% 就唔过。
5. `gap`、`restart`、`fix`、`report`、`wrong` 各自嘅 HTML 留喺 `output/htmlcov/<场景>/`。每次新一轮执行测试都会清走未合并数据，已有嘅 HTML 会保留。

预演用 Python 3.14、Floci 2.3.0、coverage.py 7.17.3 同 sysmon。镜像同依赖跟仓库锁定版本。完整结果见[实跑记录](../presentation/demo-output.md)。

完整报告入面，`src/booking.py` 有 3 行标作 excluded，係 `if TYPE_CHECKING:`、类型提示专用嘅导入同前面嘅空行。项目冇自订排除规则。101 条可执行语句每条都可以搵返相应嘅 pytest 测试名。
