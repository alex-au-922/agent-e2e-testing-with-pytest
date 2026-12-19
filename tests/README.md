# 报名服务的 20 个测试

在仓库根目录执行 `mise run test`。测试按名称显示结果，结束后在 `output/htmlcov/index.html` 查看报告。

| 文件 | 数量 | 核对什么 |
| --- | ---: | --- |
| [test_booking.py](test_booking.py) | 3 | 首次提交只占一个名额，两份独立申请得到不同票号，满额时拒绝新申请。 |
| [test_recovery.py](test_recovery.py) | 5 | 写入前超时、写入后超时、连续超时、换容器重交和缺少明细的事务错误。 |
| [test_concurrency.py](test_concurrency.py) | 2 | 两人争抢最后一个名额只能有一人成功。同一份申请同时提交两次，应拿到相同票号。 |
| [test_validation.py](test_validation.py) | 5 | 空确认号、请求干预配置、无效票号、缺少名额记录，以及恢复名额失败时的事务回滚。 |
| [test_tickets.py](test_tickets.py) | 3 | 门票只能使用一次，重复退票不会多退名额，验票与退票只能有一个成功。 |
| [test_model.py](test_model.py) | 1 | 实际询问本地 Qwen。确认报名应返回工具调用请求，单纯咨询应返回文字。没有工具执行器，名单保持为空。 |
| [test_stub.py](test_stub.py) | 1 | 单独用 Floci 的默认文字回复测试 Lambda。缺少工具调用时必须拒绝确认，所有名额保持不变。 |

## 测试如何隔离

[conftest.py](conftest.py) 注册六组 fixture。整轮测试复用启动成本高的资源，每个用例重新准备业务数据。

| 生命周期 | 文件 | 提供的资源 |
| --- | --- | --- |
| 每轮 | [docker.py](fixtures/docker.py) | 隔离网络、本轮标识和 Docker 客户端 |
| 每轮按需 | [bedrock.py](fixtures/bedrock.py) | 经校验的 Qwen 权重、llama.cpp 容器和模型地址 |
| 每轮 | [floci.py](fixtures/floci.py) | Floci 容器、宿主机地址、容器内地址和本地 SDK 客户端 |
| 共享镜像，独立代理 | [proxy.py](fixtures/proxy.py) | OpenResty 代理和测试专用的 Lua 规则 |
| 每个测试 | [dynamodb.py](fixtures/dynamodb.py) | 新表，默认 10 个名额，满额和竞争测试分别设为 0 和 1 |
| 共享镜像，独立函数 | [lambdas.py](fixtures/lambdas.py) | 一个报名函数或两个独立函数，函数只访问当前测试的表 |

## 出错也可以是正确的测试结果

在纯文字测试中，Lambda 返回 `FunctionError` 是预期行为。测试还会核对错误类型和表中剩余名额。只要程序误报成功、返回其他错误或改动了名单，测试就会失败。

有些测试让两个 Lambda 参与同一项任务。每个容器都用 coverage.py 记录当前测试名，退出前保存记录。合并后，报告会在相应行显示不同的测试名。要判断票号是否正确，仍需查看断言。

### 为什么只有一条测试绕开 Qwen？

pytest 会从当前用例所在的位置查找同名 fixture。[共享配置](fixtures/floci.py) 通过插件提供 `bedrock_internal_url`，而 [test_stub.py](test_stub.py) 在本文件内声明了同名 fixture。即使 `booking_functions` 定义在另一个文件，pytest 仍会优先使用当前测试可见的本地定义。`scope="session"` 决定实例的复用时间，覆盖关系由名称和可见范围决定。详见 [pytest 的 fixture 查找规则](https://docs.pytest.org/en/stable/reference/fixtures.html#fixture-availability)。

这个用例只替换模型端点，Lambda 和数据库仍由原来的 fixture 提供。另一个 Floci 不连接 llama.cpp，返回的消息只有文字，不包含 `toolUse`。生产代码在工具执行时记录调用编号，如果本轮没有新增编号，就不会写入报名表。
