# 用 AI 写代码，还是要测端到端

**AI 一日改五版，唔通你要亲手验五次？**

假设你系去客户现场交付嘅工程师（FDE）。倾需求、改报名系统、做测试都系你一脚踢。AI 写得快，验收如果仲要自己逐步做，每改一版你就要放低手头嘅嘢，重新报一次名。

**写完代码，企喺用家嗰边试一次。** 小林报 1 位，攞到一张入场飞。主办方查名单，应该得 1 笔，10 个空位剩 9 个，张飞嘅编号同名单对得上。你唔使先睇代码，已经讲得出点先算做啱。呢个就系黑箱测试嘅出发点。

[第 7 页](presentation/notes.md)将人手试同 pytest 逐步对照。[第 11 页](presentation/demo-output.md#book)由报名接口试到最后个结果。pytest 经 Lambda 交表，再独立查本机测试表。呢个例子冇操作手机画面或者真闸机。

如果名单已经有小林，偏偏回执迟到，再交一次会唔会扣多一个位？[第 34 页](presentation/demo-output.md#fix)一条指令重现超时，重试同核对结果。[第 48 页](presentation/demo-output.md#refactor)改咗内部方法名，测试一行都冇改。本机预演前者用咗 10.80 秒，后者 14 个测试用咗 61.75 秒。两次都系准备好环境之后嘅 pytest 计时。

[第 31 页](presentation/demo-output.md#bug)试多扣一位。[第 38 页](presentation/demo-output.md#wrong)再试一种容易睇漏嘅错。名单同余位都啱，100% 覆盖率，派出去嘅编号却对唔上。门口验飞系假设场景，测试用本机嘅报名表同回执，唔使客户资料。

AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

[PowerPoint（简体粤语）](presentation/agent-e2e-guangzhou.pptx) · [台上提示](PRESENTER.md) · [逐页讲稿](presentation/notes.md) · [实跑输出节录](presentation/demo-output.md) · [图标来源](presentation/NOTICE.md)

## 喺自己部机试一次

先装好 [uv](https://docs.astral.sh/uv/)，启动本机 [Docker](https://www.docker.com/products/docker-desktop/)。拣一个会保留本机档案嘅目录，避免断网先发现 Python 依赖仲喺云端。仓库暂时系私有，有权限先可以下载。已经有副本就喺项目目录用 `git pull --ff-only` 更新。

```sh
git clone https://github.com/alex-au-922/agent-e2e-testing-with-pytest.git
cd agent-e2e-testing-with-pytest
uv sync --locked --python 3.14
uv run --locked demo.py prepare
```

`prepare` 由 [Dockerfile](Dockerfile) 本机 build 正常、重复扣位、派错编号同改名四个 Lambda 镜像。依赖层共用，镜像名由文件内容决定，改完代码会重新 build。之后试三样嘢。第一，报一个位，回执要同名单对得上。第二，写入后拖住回复，重试只可以扣一个位。第三，问本机模型两个问题，唔执行工具。预期见到 `3 passed`。

第一次需要联网下载 Python 依赖、容器镜像同 [Qwen3 1.7B Q8_0 模型档](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF)（约 1.83 GB）。[下载程序](tests/local_model.py) 固定版本同 SHA-256，验过档案先畀容器唯读载入。以后用返 `~/.cache/hkpug-agent-e2e/Qwen3-1.7B-Q8_0.gguf`。唔使另外装模型服务、登入 AWS 或者设环境变量。

**Docker 权限**　同香港版一样，[测试环境](tests/local_stack.py) 将 `/var/run/docker.sock` 挂畀 Floci，用嚟开同删 Lambda 容器。呢个权限可以操作本机 Docker。请用自己信任嘅电脑同镜像，唔好喺共享主机接收来历不明嘅代码。正常示范只绑定本机端口，模型档唯读挂入 llama.cpp。镜像同模型会留喺本机，方便现场再跑。

想跟现场顺序试，开 `uv run --locked --offline stage.py`，按 Enter 顺住跑七段。输入名称可以跳去指定一段，`q` 离开。想试齐十二段就加 `--all`。`--offline` 限制 uv 联网，容器镜像同模型档要预先备好。测试完会关服务同删表，模型档会留低。

## Floci 接咩请求，边个负责推理？

[pytest](tests/test_booking.py#L35) 经过本机 Floci 调用 Lambda。Floci 喺 Docker 开 AWS Python 3.14 镜像，执行 [handle](agent_testing_demo/handler.py#L22)。Strands Agent 同报名工具都喺嗰个容器入面跑。测试唔会喺本机载入报名模块或者开另一条 Python 报名命令。

| 想做咩 | 接口 | 喺部机度发生咩事 |
| --- | --- | --- |
| 交一份已确认嘅申请 | Lambda `Invoke` | 只交确认号同一句报名要求。Lambda 入口会验资料，拒绝用请求更改表名同地址 |
| 问下一步做咩 | Bedrock Runtime `Converse` | Floci 转交畀 [llama.cpp](https://github.com/ggml-org/llama.cpp)，本机 Qwen 拣要唔要叫工具 |
| 真系交表 | DynamoDB `TransactWriteItems` | Strands 执行 `reserve`，工具用 boto3 交畀 Floci，一齐写名单同扣位 |
| 核对结果 | DynamoDB `Scan` | pytest 另外开一条连接，读同一张表，数人数、数空位、对编号 |

[Floci 2.3.0](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) 默认嘅 `stub` 只会回固定文字。正常报名用 `proxy`，由 [pytest](tests/local_stack.py) 开 Floci 同模型服务。Floci 将 `qwen3-1.7b` 呢个模型名传去 Docker 网络内嘅 llama.cpp。应用冇直连模型，模型服务亦冇开放主机端口。测试用本机假凭据，唔使云端推理。故障示范只会将报名工具访问 DynamoDB 嘅请求改经 OpenResty。问模型同 pytest 独立查表都直接去 Floci。

```sh
uv run --locked demo.py model
uv run --locked demo.py book
uv run --locked demo.py words
```

- **`model`** 净系问模型。`我确认报名，帮我留一个位。` 得到 `toolUse reserve`。`我净系问吓，唔报名。` 得到文字回复。呢次冇执行器，pytest 查到 0 笔，仲有 10 个位。测试睇动作，唔逐只字对佢点答。
- **`book`** 用 Lambda Invoke 交事件。Strands 收到要求先真系叫工具，张表多 1 笔，剩 9 个位。回执用工具攞到嘅原编号，唔使模型抄一次。
- **`words`** 特登开一个用默认设置嘅 Floci 做对照。佢有回复，但工具冇写入，报名程序拒绝发回执。如果正常示范嘅模型启动失败，测试会失败，唔会自动转用默认回复。

### 点解张回执要由工具出？

我试过单独叫模型照抄一串编号。嗰次工具畀嘅尾段系 `b97d796169c9`，模型写成 `b97d8c6169c9`。睇落好似一张真飞，拎去门口就对唔到。呢个系早期试模型见过一次嘅结果，唔代表平时抄错嘅比例。后面 `wrong` 会特登改错程序一行，等每次都可以重现「张飞对唔到」嘅后果。

### 第一次开唔到

- `docker info` 要睇到 Server。`uv run --locked python -V` 应该系 Python 3.14。第一次下载要连到 PyPI、Amazon ECR Public、GitHub Container Registry、Docker Hub 同 Hugging Face。
- 模型档校验失败就停低，核实缓存路径同下载来源。可以先将有问题嘅档案改名留底，再联网跑 `prepare`。唔好喺台上先下载。
- 现场开唔到 Docker 或模型，用[实跑记录](presentation/demo-output.md)对结果，讲明系预演。`model` 都需要 Docker。

## 亲眼睇一次多扣，跟住改好佢

下面两条指令分开跑。第一条会报错，退出码系 1。睇清楚系咪真系多扣咗一个位，再跑第二条。

```sh
uv run --locked demo.py bug
uv run --locked demo.py fix
```

两次跑同一个 pytest 用例。[OpenResty](https://openresty.org/en/) 喺报名工具同 Floci 之间做代理。转交申请、拖住回复呢两步，用 Lua 写成规则。

1. pytest 喺[同一条测试](tests/test_booking.py#L114)拣超时位置。今次拣写入后超时，[fixture](tests/local_stack.py#L122) 写出嘅 `fault_mode.lua` 得一行 `return "timeout-after-commit"`，再将档案[挂入代理容器](tests/local_stack.py#L137)。
2. [nginx.conf](tests/openresty/nginx.conf#L26) 入面嘅 `access_by_lua_block` 会执行 [booking_fault.lua](tests/openresty/booking_fault.lua)。今次只处理第一笔报名写入，重试照常转发。
3. `ngx.location.capture` 先将申请转交畀 Floci。收到写入成功嘅回应之后，`ngx.sleep(4)` 先至等多 4 秒。张名单已经有小林，仲有 9 个位。
4. 报名工具只等 2 秒。等唔到回音就交返「结果未知」，程式准再问一次，Qwen 今次要求助手再交。pytest 查表直接去 Floci，唔经呢个代理。

| 可以直接睇到嘅结果 | 错版 `bug` | 修正版 `fix` |
| --- | --- | --- |
| 用户确认 / 工具执行 | 1 次 / 2 次 | 1 次 / 2 次 |
| 报名记录 / 剩余名额 | 2 笔 / 8 个 | 1 笔 / 9 个 |
| 第一次写入同重试嘅回执编号 | 唔同 | 一样 |
| pytest | `assert 8 == 9` | `1 passed` |

每次叫工具都有新嘅 `call_id`。用佢认报名，重试就变咗新嘅一笔。用小林交表前已经有嘅 `confirmation_id`，就认得两次都系同一份申请。写入成功先会有 `booking_id`，即系张回执个编号。故事里面叫「小林」，演示表用确认号认返份申请，唔使储人名。

## 自己写第一条测试

由公开嘅 Lambda 接口报名，再直接读表。下面节录[同一条测试](tests/test_booking.py#L84)，省略最后打印示范结果嗰几行。

```python
def test_one_confirmation_takes_one_seat(
    table: BookingTable, function: BookingLambda
) -> None:
    result = book(function)

    remaining, booking_ids = persisted_state(table)

    assert remaining == 9
    assert booking_ids == [result["booking_id"]]
```

[book()](tests/test_booking.py#L50) 先睇 Invoke 嘅 HTTP 状态同 `FunctionError`。即使 HTTP 回 200，都要检查函数执行嗰阵有冇报错。名单要啱啱好得一个编号，仲要同回执一样。改名、换写法，都唔使模拟某个内部方法。要证明超时真系发生过，就再查代理记录同工具执行次数。

你可以拣一个做多次就会出事嘅动作，例如领券。特登令派完券嗰次回应迟到，从用户入口再试，自己去查户口。张券应该得一张，券号要同画面一致。就算你嘅应用冇 Agent，AI 改完代码之后都可以用返呢条测试验收。

## 跟投影片逐段重跑

PowerPoint 共 48 页。放映、讲稿同终端用同一套页码。开 `uv run --locked --offline stage.py` 跟住现场七段，或者拣下面任何一条指令独立跑。只有 `bug` 同 `wrong` 预期会报错。佢哋同 `refactor` 只改临时副本，测试原样复制，跑完会清理。

第 38 页跑 `wrong`，`stage.py` 会核对失败原因、测试数同覆盖率，最后印出名单同回执嘅完整编号。编号每次都会变，只比较同一轮输出。单独跑 `demo.py wrong` 可以喺失败详情睇到两个编号。

| 页 | 示范 | 指令 | 睇咩结果 |
| ---: | --- | --- | --- |
| 11 | 现场 1 | `uv run --locked demo.py book` | 回执号对得上独立查到嘅编号。名单 1 笔，空位 10 → 9。 |
| 15 | 任选 | `uv run --locked demo.py words` | Floci 默认净系回固定文字。冇执行工具，冇回执，空位 10。 |
| 17 | 现场 2 | `uv run --locked demo.py model` | 「确认」有工具请求，「查询」净系回文字。今次刻意唔执行，名单 0 笔。 |
| 24 | 任选 | `uv run --locked demo.py gap` | 抽起 3 条会用返原编号嘅测试，11 个照过。第 63 行变红，整体 98%。 |
| 25 | 现场 3 | `uv run --locked demo.py restart` | 两个容器 ID 唔同，右边报名编号一样。单跑呢条，第 63 行有 1 ctx。 |
| 30 | 任选 | `uv run --locked demo.py timeouts` | 写入前同写入后各试一次。前者要补登记，后者要攞返原回执。 |
| 31 | 现场 4 | `uv run --locked demo.py bug` | 错版将重试当新申请。两个编号，名单 2 笔，剩 8 位。预期见到 assert 8 == 9。 |
| 34 | 现场 5 | `uv run --locked demo.py fix` | 同一条测试，工具照样行两次。首次写入同回执同号，名单 1 笔，剩 9 位。 |
| 35 | 任选 | `uv run --locked demo.py report` | 14 个过晒。只计应用，79 条 Python 语句同 8 个分支结果全部行过。 |
| 38 | 现场 6 | `uv run --locked demo.py wrong` | 1 笔，剩 9 位。名单同回执唔同号。覆盖率仲系 100%，但 3 个测试唔过，呢版唔交。 |
| 46 | 现场 7 | `uv run --locked demo.py race` | 争最后一位得一个人成功。同一份确认交两次，攞返同一个号，只扣一个位。 |
| 48 | 任选 | `uv run --locked demo.py refactor` | 将内部 reserve 方法改名为 reserve_seat。测试改 0 行，14 个照过。 |

`restart`、`gap`、`report`、`wrong` 分别产生 `htmlcov/<名称>/index.html`。HTML 喺本机生成，四份可以并排睇。头三条会清理之前嘅原始覆盖数据，同一个目录请逐条跑。

## 换一个 Lambda，再交同一份申请

1. [pytest fixture](tests/local_stack.py) 开 Docker 网络、Floci 同模型服务。每条测试有自己一张表，初始 10 个位。Floci 用 `PackageType="Image"` 开报名 Lambda。pytest 同 Lambda 都经 AWS SDK 访问本机服务。
2. [报名入口](agent_testing_demo/handler.py) 用 Pydantic 验事件，确认号由应用保管。[Strands](agent_testing_demo/booking.py) 只会收到一个叫 `reserve` 嘅工具。每轮最多一次动作，第一次结果未明先可以再问模型一次。若然连续两次超时，就唔派飞。
3. [DynamoDB 交易](agent_testing_demo/booking.py#L34) 一齐登记同扣位，条件系确认号未用过、仲有位。冲突后查到同一份报名，就畀返原本个编号。冇记录就拒绝。并发示范有两个 Lambda 容器，共用同一张表。
4. [换容器测试](tests/test_booking.py#L205) 第一次 Invoke 成功后，pytest 特登关咗回执内容，唔读个号。删咗第一个 Lambda，直接查表记低编号，开另一个 Lambda 再交同一份确认。测试会比对两个 Docker 容器 ID，确认换过容器，再核对回执、名单同空位。呢段模拟用户冇保留回执。真正嘅读取超时由 `timeouts` 用 OpenResty 重现。

## coverage.py 点包住 Lambda？

[Dockerfile](Dockerfile) 嘅 ENTRYPOINT 先开 `coverage run`，再喺同一个 Python 进程运行 Lambda runtime client `awslambdaric`。佢接到事件就交畀 `agent_testing_demo.handler.handle`。[部署时](tests/local_stack.py#L215) 会将 pytest 完整测试名作为 `COVERAGE_CONTEXT` 交入容器，自己唔使设。终端脚本会开 pytest 同 coverage 命令，测试报名就用 Lambda Invoke。

[配置](pyproject.toml) 开咗 `parallel` 同 `relative_files`。每个容器各自储一份数据。Lambda 派完回执会等下一次请求，[pytest 收尾](tests/lambda_image.py) 先发 `SIGUSR1` 通知 coverage.py 储存，等完成再复制返本机，之后先删函数。`coverage combine` 将记录合并，`coverage html --show-contexts` 显示测试名。强制关机就未必有完整记录。

```sh
uv run --locked demo.py gap
uv run --locked demo.py restart
uv run --locked demo.py report
```

开 `htmlcov/<场景>/index.html`，点 `booking.py` 再去第 63 行 `return original_id`。试吓自己揾返边条测试真系行到「交还原编号」。

| 场景 | 睇到咩 |
| --- | --- |
| `gap` | 抽起换容器、写入后超时、同时重交同一份报名三条测试。其余 11 条都过，呢一行仍然红色，整体 98% |
| `restart` | 只跑换容器嗰一条。点开 `1 ctx`，见到 `test_fresh_lambda_recovers_booking_after_commit` |
| `report` | 14 条全部通过，呢行有 3 个测试名。13 条由 Lambda 入口试报名，另 1 条直接问模型 |
| `wrong` | 刻意派错编号。3 条失败，11 条通过。覆盖率照样系 100% |

分母只计 `agent_testing_demo/`。今次有 79 条可执行语句同 8 个分支结果，全部行过。类型检查嘅排除行喺报告有列出。Floci、模型、Lua、第三方库同测试脚本都唔计算。

```sh
uv run --locked pytest -q
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
```

## 上线之前仲要试乜

今次用固定版本嘅 Qwen、两句粤语输入同已确认嘅申请。温度调到 0 都唔保证次次会拣同一动作。换模型、换问法或者换机器要再试。上线之前要另验授权、AWS 服务差异、反应时间同资源开支。并发测试开两个独立 Lambda 容器，验证最后结果，唔保证两个请求同一刻到达。
