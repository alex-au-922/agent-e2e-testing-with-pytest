# 用 AI 写代码，还是要测端到端

**假设仲有十分钟开场，门口认唔到小林张飞。客户问你「咁叫佢再报一次，得唔得？」**

假如你系落到客户现场负责交付嘅工程师（FDE），叫佢再报可能扣多一个位，叫佢等又可能根本未登记。趁未交货，喺本机重现两种超时。由报名入口试，再自己查表。小林只确认一次，名单应该得一笔，10 个空位剩 9 个，佢手上张飞嘅编号要对得上名单。AI 改完代码，再跑同一条测试就可以验多次。

[第 31 页](presentation/demo-output.md#bug)试多扣一位。[第 38 页](presentation/demo-output.md#wrong)再试一种容易睇漏嘅错。名单同余位都啱，100% 覆盖率，派出去嘅编号却对唔上。门口验飞系假设场景，测试用本机嘅报名表同回执，唔使客户资料。

AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

[PowerPoint（简体粤语）](presentation/agent-e2e-guangzhou.pptx) · [台上提示](PRESENTER.md) · [逐页讲稿](presentation/notes.md) · [实跑输出节录](presentation/demo-output.md) · [图标来源](presentation/NOTICE.md)

## 喺自己部机试一次

先装好 [uv](https://docs.astral.sh/uv/)，启动本机 [Docker](https://www.docker.com/products/docker-desktop/)。仓库暂时系私有，有权限先可以下载。已经有副本就喺项目目录用 `git pull --ff-only` 更新。

```sh
git clone https://github.com/alex-au-922/agent-e2e-testing-with-pytest.git
cd agent-e2e-testing-with-pytest
uv sync --locked --python 3.14
uv run --locked demo.py prepare
```

`prepare` 一次过试三样嘢。第一，报一个位，回执要同名单对得上。第二，写入后拖住回复，重试只可以扣一个位。第三，问本机模型两个问题，唔执行工具。预期见到 `3 passed`。

第一次需要联网下载 Python 依赖、容器镜像同 [Qwen3 1.7B Q8_0 模型档](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF)（约 1.83 GB）。[下载程序](tests/local_model.py) 固定版本同 SHA-256，验过档案先畀容器唯读载入。以后用返 `~/.cache/hkpug-agent-e2e/Qwen3-1.7B-Q8_0.gguf`。唔使另外装模型服务、登入 AWS 或者设环境变量。

想跟现场顺序试，开 `uv run --locked --offline stage.py`，按 Enter 顺住跑七段。输入名称可以跳去指定一段，`q` 离开。想试齐十二段就加 `--all`。`--offline` 限制 uv 联网，容器镜像同模型档要预先备好。测试完会关服务同删表，模型档会留低。

## Floci 接咩请求，边个负责推理？

[报名程序](agent_testing_demo/__main__.py) 用同一个地址连 Floci。佢有两个 AWS 接口，一条问模型，一条写名单。

| 想做咩 | 程序用咩接口 | 喺部机度发生咩事 |
| --- | --- | --- |
| 问下一步做咩 | Bedrock Runtime `Converse` | Floci 转交畀 [llama.cpp](https://github.com/ggml-org/llama.cpp)，本机 Qwen 拣要唔要叫工具 |
| 真系交表 | DynamoDB `TransactWriteItems` | Strands 执行 `reserve`，工具用 boto3 交畀 Floci，一齐写名单同扣位 |
| 核对结果 | DynamoDB `Scan` | pytest 另外开一条连接，读同一张表，数人数、数空位、对编号 |

[Floci 2.3.0](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) 默认嘅 `stub` 只会回固定文字。正常报名用 `proxy`，由 [pytest](tests/test_booking.py) 开 Floci 同模型服务。Floci 将 `qwen3-1.7b` 呢个模型名传去 Docker 网络内嘅 llama.cpp。应用冇直连模型，模型服务亦冇开放主机端口。测试用本机假凭据，唔使云端推理。故障示范会喺同一个地址前面加 OpenResty。

```sh
uv run --locked demo.py model
uv run --locked demo.py book
uv run --locked demo.py words
```

- **`model`** 净系问模型。`我确认报名，帮我留一个位。` 得到 `toolUse reserve`。`我净系问吓，唔报名。` 得到文字回复。呢次冇执行器，pytest 查到 0 笔，仲有 10 个位。测试睇动作，唔逐只字对佢点答。
- **`book`** 由用户平时用嘅命令开始。Strands 收到要求先真系叫工具，张表多 1 笔，剩 9 个位。回执用工具攞到嘅原编号，唔使模型抄一次。
- **`words`** 特登开一个用默认设置嘅 Floci 做对照。佢有回复，但工具冇写入，报名程序拒绝发回执。如果正常示范嘅模型启动失败，测试会失败，唔会自动转用默认回复。

### 点解张回执要由工具出？

我试过单独叫模型照抄一串编号。嗰次工具畀嘅尾段系 `b97d796169c9`，模型写成 `b97d8c6169c9`。睇落好似一张真飞，拎去门口就对唔到。呢个系早期试模型见过一次嘅结果，唔代表平时抄错嘅比例。后面 `wrong` 会特登改错程序一行，等每次都可以重现「张飞对唔到」嘅后果。

### 第一次开唔到

- `docker info` 要睇到 Server。`uv run --locked python -V` 应该系 Python 3.14。第一次下载要连到 GitHub Container Registry、Docker Hub 同 Hugging Face。
- 模型档校验失败就停低，核实缓存路径同下载来源。可以先将有问题嘅档案改名留底，再联网跑 `prepare`。唔好喺台上先下载。
- 现场开唔到 Docker 或模型，用[实跑记录](presentation/demo-output.md)对结果，讲明系预演。`model` 都需要 Docker。

## 亲眼睇一次多扣，跟住改好佢

下面两条指令分开跑。第一条会报错，退出码系 1。睇清楚系咪真系多扣咗一个位，再跑第二条。

```sh
uv run --locked demo.py bug
uv run --locked demo.py fix
```

两次跑同一个 pytest 用例。[OpenResty](https://openresty.org/en/) 喺报名工具同 Floci 之间做代理。转交申请、拖住回复呢两步，用 Lua 写成规则。

1. pytest 喺[同一条测试](tests/test_booking.py#L254)拣超时位置。今次拣写入后超时，[fixture](tests/test_booking.py#L111) 写出嘅 `fault_mode.lua` 得一行 `return "timeout-after-commit"`，再将档案[挂入代理容器](tests/test_booking.py#L127)。
2. [nginx.conf](tests/openresty/nginx.conf#L25) 入面嘅 `access_by_lua_block` 会执行 [booking_fault.lua](tests/openresty/booking_fault.lua)。今次只处理第一笔报名写入，重试照常转发。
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

由公开指令报名，再直接去资料库查。[呢个测试](tests/test_booking.py)最尾两行就系门口验飞嘅要求。

```python
def test_one_confirmation_takes_one_seat(table: BookingTable) -> None:
    result = booking_result(book(table))

    remaining, booking_ids = persisted_state(table)
    assert remaining == 9
    assert booking_ids == [result["booking_id"]]
```

`booking_ids` 要同右手边嘅清单完全一样。有多一笔、少一笔、或者派错编号，都会报错。`booking_result` 亦会核对程序退出状态同工具调用号。超时用例另查代理记录同工具次数，证明确实发生咗重试。

你可以拣一个做多次就会出事嘅动作，例如领券。特登令派完券嗰次回应迟到，从用户入口再试，自己去查户口。张券应该得一张，券号要同画面一致。就算你嘅应用冇 Agent，AI 改完代码之后都可以用返呢条测试验收。

## 跟投影片逐段重跑

PowerPoint 共 48 页。放映、讲稿同终端用同一套页码。开 `uv run --locked --offline stage.py` 跟住现场七段，或者拣下面任何一条指令独立跑。只有 `bug` 同 `wrong` 预期会报错。佢哋同 `refactor` 只改临时副本，测试原样复制，跑完会清理。

第 38 页跑 `wrong`，`stage.py` 会核对失败原因、测试数同覆盖率，最后印出名单同回执嘅完整编号。编号每次都会变，只比较同一轮输出。单独跑 `demo.py wrong` 可以喺失败详情睇到两个编号。

| 页 | 示范 | 指令 | 睇咩结果 |
| ---: | --- | --- | --- |
| 11 | 现场 1 | `uv run --locked demo.py book` | 回执号对得上独立查到嘅编号。名单 1 笔，空位 10 → 9。 |
| 15 | 任选 | `uv run --locked demo.py words` | Floci 默认净系回固定文字。冇执行工具，冇回执，空位 10。 |
| 17 | 现场 2 | `uv run --locked demo.py model` | 「确认」有工具请求，「查询」净系回文字。今次刻意唔执行，名单 0 笔。 |
| 24 | 任选 | `uv run --locked demo.py gap` | 抽起重开程式嗰条，13 个照过，覆盖率跌到 98%。第 121 行变红。 |
| 25 | 现场 3 | `uv run --locked demo.py restart` | 先抄低名单个号，重开收到同一个号。喺第 121 行按 1 ctx，睇返测试名。 |
| 30 | 任选 | `uv run --locked demo.py timeouts` | 写入前同写入后各试一次。前者要补登记，后者要攞返原回执。 |
| 31 | 现场 4 | `uv run --locked demo.py bug` | 错版将重试当新申请。两个编号，名单 2 笔，剩 8 位。预期见到 assert 8 == 9。 |
| 34 | 现场 5 | `uv run --locked demo.py fix` | 同一条测试，工具照样行两次。首次写入同回执同号，名单 1 笔，剩 9 位。 |
| 35 | 任选 | `uv run --locked demo.py report` | 14 个过晒。只计应用，96 条 Python 语句同 12 个分支结果全部行过。 |
| 38 | 现场 6 | `uv run --locked demo.py wrong` | 1 笔，剩 9 位。名单同回执唔同号。覆盖率仲系 100%，但 3 个测试唔过，呢版唔交。 |
| 46 | 现场 7 | `uv run --locked demo.py race` | 争最后一位得一个人成功。同一份确认交两次，攞返同一个号，只扣一个位。 |
| 48 | 任选 | `uv run --locked demo.py refactor` | 将内部 reserve 方法改名为 reserve_seat。测试改 0 行，14 个照过。 |

`restart`、`gap`、`report`、`wrong` 分别产生 `htmlcov/<名称>/index.html`。HTML 喺本机生成，四份可以并排睇。头三条会清理之前嘅原始覆盖数据，同一个目录请逐条跑。

## 开表、写入同重开程序

1. [pytest](tests/test_booking.py) 用 Testcontainers 开 Docker 网络同 Floci。正常用例共用同一组服务，每条测试有自己一张新表。`book()` 启动真嘅 [Python 报名命令](agent_testing_demo/__main__.py)，测试用另一条连接直接读 Floci 嘅 DynamoDB API。
2. 入口用 Pydantic 验资料。应用保管确认号，只畀 [Strands Agent](agent_testing_demo/booking.py) 一个可以调用嘅工具。模型负责拣下一步，同一份申请嘅确认号始终由应用提供。
3. `timeouts` 仲会试埋第一次根本未写入。两种情况代理都等 4 秒再回 504。SDK 第 2 秒已经读超时，每个请求只试一次。[Strands](agent_testing_demo/booking.py) 每轮只准执行一个动作，第一次结果未知先容许再问模型。模型可以叫工具重试一次。连续两次都超时，就停低，唔派回执。
4. [资料库写入](agent_testing_demo/booking.py) 将加一笔报名同扣位放喺同一笔事务。确认号未用过、仲有位，先会一齐写入。遇到冲突就查旧记录，查得到先交返原编号。
5. `--crash-after-commit` 模拟写完即刻中断。退出码 75 系本例约定。pytest 先查表，再用同一份确认启动全新程序。新程序冇收到测试记低嘅回执编号。

## 点样知道仲漏咗边条路

```sh
uv run --locked pytest -q
uv run --locked demo.py report
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
```

14 个测试入面有 12 个由报名命令进入，`model` 直接试 Floci 嘅模型接口，另外一条确认载入模块时唔会自动报名。外层 `coverage run -m pytest` 记录直接调用嘅 Python 接口。pytest 嘅 `book()` 另外用 `coverage run --context` 包住每个报名命令，带埋完整测试名。

[配置](pyproject.toml) 入面 `parallel = true` 令每个程序分开储数据，`patch = ["_exit"]` 喺程序主动用 `os._exit` 离开前先储低。`coverage combine` 合并，`coverage html --show-contexts` 出报告。打开 `htmlcov/report/index.html`，拣 `booking.py`，去第 121 行 `os._exit(CRASH_EXIT_CODE)`，按 `1 ctx` 睇边个测试行过。突然断电或者强制结束程序就冇呢个保证。

报告只计 `agent_testing_demo/` 里面嘅 Python 代码，96 条可执行语句同 12 个分支结果全部行过。类型检查块嘅排除行会喺报告列明。测试、演示脚本、Lua、第三方库同云服务唔计入分母。故意派错回执照样可以有 100%，比较实际结果先捉到个错。

## 上线之前仲要试乜

今次用固定版本嘅 Qwen、两句粤语输入同已确认嘅申请。温度调到 0 都唔保证次次会拣同一动作。换模型、换问法或者换机器要再试。上线之前要另验授权、AWS 服务差异、反应时间同资源开支。并发测试开两个独立程序，验证最后结果，唔保证两个请求同一刻到达。
