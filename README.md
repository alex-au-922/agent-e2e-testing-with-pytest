# 用 AI 写代码，还是要测端到端

**小林按咗一次「确认」。等极都冇回音，助手帮佢再交一次。原本有 10 个位，点解得返 8 个？**

喺门口验飞，你要睇三样嘢。小林个名只出现一次，仲有 9 个空位，佢手上张飞嘅编号要对得上张名单。就算 AI 改晒入面啲代码，呢三个要求都冇变。

AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

[PowerPoint（简体粤语）](presentation/agent-e2e-guangzhou.pptx) · [台上提示](PRESENTER.md) · [逐页讲稿](presentation/notes.md) · [实跑输出节录](presentation/demo-output.md)

## 喺自己部机试一次

装好 [uv](https://docs.astral.sh/uv/)，启动本机 [Docker](https://www.docker.com/products/docker-desktop/)。仓库暂时系私有，下载需要 GitHub 权限。已经有副本就喺项目目录用 `git pull --ff-only` 更新。

```sh
git clone https://github.com/alex-au-922/agent-e2e-testing-with-pytest.git
cd agent-e2e-testing-with-pytest
uv sync --locked --python 3.14
uv run --locked demo.py book
```

第一次要上网下载 Python 依赖同容器镜像。测试会自动开 Floci、建表、放入 10 个空位，做完就清理。唔使 AWS 账号、模型密钥、环境变量开关，亦唔使另外装模型。请用本机 Docker，只向本地服务运行演示。

由头放映会见到 45 页，编辑画面另外有 10 页畀问答用。跟住台上试，开 `uv run --locked stage.py`，按 Enter 顺住跑 `book`、`model`、`bug`、`fix`、`restart`、`report`、`refactor`。输入名称可以跳去指定一段，`q` 离开。想试齐 12 段就用 `uv run --locked stage.py --all`。

### 第一次开唔到

- GitHub 话搵唔到仓库，先确认登录紧获授权嘅账号。私有仓库未开放下载。
- 开唔到容器，先跑 `docker info`。要见到 Server 部分，确认 Docker 已开同当前账号用得到。初次下载失败就先检查联网同镜像下载权限。
- 跑 `uv run --locked python -V` 应见到 Python 3.14。依赖未齐就先联网跑返上面嗰条 `uv sync`。
- 测试会自己开 Floci 同 OpenResty。唔使另开 AWS 服务，亦唔使改云端权限。要确认环境正常，先跑 `book`，再跑 `fix`。

## 唔开 Docker，点样试个助手会唔会再交表？

做完 `uv sync` 就可以试呢一段。唔使下载模型，亦唔使连去网上嘅模型服务。

```sh
uv run --locked demo.py model
```

[ScriptedModel](agent_testing_demo/scripted_model.py) 系呢个项目自己写嘅 Python 类，实现咗 [Strands 嘅模型接口](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/model-providers/custom_model_provider/)。佢按剧本发出「请执行报名工具」嘅指示。[呢条 pytest 测试](tests/test_scripted_model.py) 自己扮报名工具，话畀佢知两次都等唔到回执。

```python
model = ScriptedModel()
first_call = requested_call(model, PROMPT)

retry_call = requested_call(model, [tool_reply(first_call, OUTCOME_UNKNOWN)])
assert retry_call != first_call

with pytest.raises(RuntimeError, match="still unknown after one retry"):
    stream_events(model, [tool_reply(retry_call, OUTCOME_UNKNOWN)])
```

第一次话「结果未知」，剧本要求再试一次。第二次都未知，就要停低报错。见到 `1 passed`，代表佢识得停。**呢次要求交表两次，实际执行工具零次。** 仲未验到小林有冇位。

换返 `book` 或 `fix`，[入口](agent_testing_demo/__main__.py) 会将 `ScriptedModel()` 交畀 [报名程序](agent_testing_demo/booking.py)。Strands 照剧本真系调用 `reserve`，工具经 boto3 写入 Floci 里面嗰张本机报名表。pytest 另外查表，自己数有几笔、剩几个位，再对回执。呢段先试到由用户入口去到名单嘅行为。

## 亲眼睇一次多扣，跟住改好佢

下面两条指令分开跑。第一条会报错，退出码系 1。睇清楚系咪真系多扣咗一个位，再跑第二条。

```sh
uv run --locked demo.py bug
uv run --locked demo.py fix
```

两次跑同一个 pytest 用例。[OpenResty](https://openresty.org/en/) 喺报名工具同 Floci 之间做代理。转交申请、拖住回复呢两步，用 Lua 写成规则。

1. [nginx.conf](tests/openresty/nginx.conf) 入面嘅 `access_by_lua_block` 会执行 [booking_fault.lua](tests/openresty/booking_fault.lua)。今次只处理第一笔报名写入，重试照常转发。
2. `ngx.location.capture` 先将申请转交畀 Floci。收到写入成功嘅回应之后，`ngx.sleep(4)` 先至等多 4 秒。张名单已经有小林，仲有 9 个位。
3. 报名工具只等 2 秒。等唔到回音就交返「结果未知」，剧本叫助手再交一次。pytest 查表直接去 Floci，唔经呢个代理。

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

`booking_ids` 要同右手边嘅清单完全一样。有多一笔、少一笔、或者派错编号，都会报错。`booking_result` 亦会核对程序退出状态同助手答嘅编号。超时用例另查代理记录同工具次数，证明确实发生咗重试。

你可以拣一个做多次就会出事嘅动作，例如领券。特登令派完券嗰次回应迟到，从用户入口再试，自己去查户口。张券应该得一张，券号要同画面一致。就算你嘅应用冇 Agent，AI 改完代码之后都可以用返呢条测试验收。

## 跟投影片逐段重跑

下表用 PowerPoint 编辑画面嘅原页码。`uv run --locked demo.py` 后面加下面嘅名称。每条都可以独立跑。只有 `bug` 同 `wrong` 预期会报错。`bug`、`wrong` 同 `refactor` 只改临时副本，测试代码原样复制，跑完会清理。

| 页 | 指令 | 现场睇边度 |
| --- | --- | --- |
| 12 | `uv run --locked demo.py book` | 独立查表，回执编号要对得上 |
| 17 | `uv run --locked demo.py model` | 只试剧本。第一次结果未知就要求再交，第二次就停。工具实际执行 0 次。 |
| 18 | `uv run --locked demo.py words` | 模型净系讲成功，冇回执，仲有 10 个位 |
| 27 | `uv run --locked demo.py bug` | 只确认一次，扣咗两个位 |
| 31 | `uv run --locked demo.py fix` | 同样超时，重试攞返原编号 |
| 32 | `uv run --locked demo.py timeouts` | 写入前、写入后分别超时，最后都剩 9 位 |
| 36 | `uv run --locked demo.py restart` | 写完就退出，重开攞返原回执 |
| 41 | `uv run --locked demo.py gap` | 抽起重启测试，20 个都过，报告第 97 行仲系红色 |
| 42 | `uv run --locked demo.py report` | 加返重启测试，点开 `1 ctx` 睇测试名 |
| 45 | `uv run --locked demo.py wrong` | 故意派错编号，覆盖率仲系 100%，3 个测试唔过 |
| 48 | `uv run --locked demo.py race` | 两个人争最后一位只可以有一个成功，同一份确认交两次就要攞到同一个编号 |
| 51 | `uv run --locked demo.py refactor` | 改内部方法名同调用位置，原来 21 个测试照过 |

`restart`、`gap`、`report`、`wrong` 分别产生 `htmlcov/<名称>/index.html`。HTML 喺本机生成，四份可以并排睇。头三条会清理之前嘅原始覆盖数据，同一个目录请逐条跑。

## 开表、写入同重开程序

1. [pytest](tests/test_booking.py) 用 Testcontainers 开 Docker 网络同 Floci。成轮测试共用 Floci，每个用例一张新表。`book()` 启动真嘅 [Python 报名命令](agent_testing_demo/__main__.py)，测试用另一条连接直接读 Floci 嘅 DynamoDB API。
2. 入口用 Pydantic 验资料。应用保管确认号，只畀 [Strands Agent](agent_testing_demo/booking.py) 一个可以调用嘅工具。模型负责拣下一步，同一份申请嘅确认号始终由应用提供。
3. `timeouts` 仲会试埋第一次根本未写入。两种情况代理都等 4 秒再回 504。SDK 第 2 秒已经读超时，每个请求只试一次。第二次调用由助手发起。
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

21 个测试入面有 10 个经命令行做端到端测试，11 个直接试 Python 接口。`model` 同 `words` 都属于后者。外层 `coverage run -m pytest` 记录直接调用嘅 Python 接口。pytest 嘅 `book()` 另外用 `coverage run --context` 包住每个报名命令，带埋完整测试名。

[配置](pyproject.toml) 入面 `parallel = true` 令每个程序分开储数据，`patch = ["_exit"]` 喺程序主动用 `os._exit` 离开前先储低。`coverage combine` 合并，`coverage html --show-contexts` 出报告。打开 `htmlcov/report/index.html`，拣 `booking.py`，去第 97 行 `os._exit(CRASH_EXIT_CODE)`，按 `1 ctx` 睇边个测试行过。突然断电或者强制结束程序就冇呢个保证。

报告只计 `agent_testing_demo/` 里面嘅 Python 包括剧本模型，120 条可执行语句同 24 个分支结果全部行过。类型检查块嘅排除行会喺报告列明。测试、演示脚本、Lua、第三方库同云服务唔计入分母。故意派错回执照样可以有 100%，比较实际结果先捉到个错。

## 上线之前仲要试乜

呢套本机测试固定咗模型下一步，假设小林已经获授权。真模型识唔识重试、AWS 权限同事务实况、反应时间同资源开支，都要另外验。并发测试开两个独立程序，验证最后结果，唔保证两个请求同一刻到达。
