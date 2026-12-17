# 用 AI 写代码，还是要测端到端

**AI 一日帮我改五次，唔通我又要人手试五次？**

个客问我「你哋成 team 有几多人㗎？」写 code 嗰个、负责 deploy 嗰个、做 testing 嗰个，全部都係我一个人。做 FDE 好多时要一脚踢，想快啲知改完有冇整坏其他嘢，就由平时人手点试开始。

假设小林手机有张电子门票，门口职员喺名单搵唔到上面个编号。叫佢报多次得唔得？万一佢已经报咗名，会唔会用多一个位？

我会先扮小林报一个位，再扮主办方查名单。**原本 10 个位，应该剩返 9 个。名单得一笔报名，编号仲要同小林收到嗰个一样。** 跟住试埋门口扫两次，或者未入场就撳两次退飞。将呢几步写成 pytest 测试，以后改几多次都可以再试。就算用 AI 写嘅係普通网站，都可以咁样验收。

AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

[PowerPoint](presentation/agent-e2e-guangzhou.pptx) · [逐页讲稿](presentation/notes.md) · [上台提示](PRESENTER.md) · [本机实跑结果](presentation/demo-output.md) · [测试点写](tests/README.md) · [换语言点样量覆盖率](presentation/coverage.md) · [图标来源](presentation/NOTICE.md)

## 喺本机跑一次

先启动本机 Docker，装好 [uv](https://docs.astral.sh/uv/)。呢个 repo 暂时未公开，要有权限先可以 clone。已有副本就入项目目录行 `git pull --ff-only`。

```sh
git clone https://github.com/alex-au-922/agent-e2e-testing-with-pytest.git
cd agent-e2e-testing-with-pytest
uv sync --locked --python 3.14
uv run --locked demo.py prepare
```

第一次要联网攞依赖、镜像同 [Qwen3 1.7B Q8_0](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF)（约 1.83 GB）。[模型 fixture](tests/fixtures/bedrock.py) 核对 SHA-256，再由 llama.cpp 只读载入 `~/.cache/hkpug-agent-e2e/Qwen3-1.7B-Q8_0.gguf`。准备好会见到 `4 passed`。唔使 AWS 账号、模型密钥或者测试开关。

Floci 要用本机 Docker socket 开 Lambda。请喺自己信任嘅开发机用本机 Docker，确保 Docker 可以读到项目、临时目录同模型缓存。唔好将 socket 暴露畀其他人。第一次预演要留时间畀镜像构建，台上会复用 Docker 缓存。

## 跟住投影片睇两段 code

第 18 页同第 28 页净係睇 code。直接打开下面嘅档案，唔使开 Docker。

- **第 18 页**　喺 [floci.py](tests/fixtures/floci.py) 搵 `floci_internal_url`，再喺 [lambdas.py](tests/fixtures/lambdas.py) 搵 `AWS_ENDPOINT_URL`。开 Lambda 嗰阵就畀咗佢个地址，报名程式照用平时嗰套 AWS SDK。
- **第 28 页**　喺 [lambdas.py](tests/fixtures/lambdas.py) 同 [pyproject.toml](pyproject.toml) 搵 `COVERAGE_CONTEXT`。pytest 将测试名传入 Lambda，coverage.py 将个名记喺执行过嘅代码隔篱。

## 跟第 37 页试一次

```sh
uv run --locked --offline stage.py
```

按一次 Enter，净係跑 `fix` 呢个测试。第一次登记已经扣咗位，OpenResty 拖慢回复，助手就交多次同一份表。对返两个编号，再睇「工具执行 2 次、名单 1 笔、剩 9 个位」。跑完会自动停。第 38 页嘅 100% 係之前跑齐 20 个测试嘅结果。

## 自己试埋其他情况

想对比错版同改好嗰版，行 `uv run --locked --offline stage.py --start bug`，跟住再跑上面嗰句。[预演记录](presentation/demo-output.md) 有齐 13 段嘅命令同输出。`uv run --locked --offline stage.py --all` 可以由头逐段试。

| 跑边段 | 点解要睇 | 应该见到 |
| --- | --- | --- |
| [book](presentation/demo-output.md#book) | 正常交一次表 | 名单 1 笔，剩 9 位，编号对得上 |
| [bug](presentation/demo-output.md#bug) | 登记完先超时。助手再试嗰阵，错用咗每次都会变嘅工具调用编号 | 同一份表扣咗两个位，`assert 8 == 9`，pytest 退出码为 1 |
| [fix](presentation/demo-output.md#fix) | 再跑同一个测试，改用报名表上面嘅确认号 | 工具执行两次，小林只报咗一次名，剩返 9 个位，编号同第一次登记嗰个一样 |
| [tickets](presentation/demo-output.md#tickets) | 同一张飞扫两次、退两次，或者门口验飞嗰阵同时退飞 | 入场一次。取消只退返一个位。两边同时做，只可以有一边成功 |

`bug`、`wrong` 同 `refactor` 喺临时副本改一行或改名，唔会郁你个工作目录。单独跑 `bug` 同 `wrong` 会保留 pytest 嘅失败退出码。[台上模式](stage.py) 会检查失败原因，唔会将随便一个错误当示范成功。

## 跟住一份报名表睇代码

1. [测试](tests/test_booking.py) 经 Lambda Invoke 交一份已确认嘅申请。测试用另一条连接直查 DynamoDB。呢度验 API 到名单，冇模拟手机画面或者实体闸机。
2. [入口](src/handler.py) 跟香港站一样用 Lambda Powertools 嘅 `@event_parser` 验 [Request](src/models.py)。报名照旧传确认号同提示，两样都唔可以留空。验飞同退飞传确认号、报名编号同动作。[Settings](src/settings.py) 从部署环境读表名同模型名。测试用嘅地址喺 [创建 Lambda](tests/fixtures/lambdas.py) 嗰阵传入。
3. [BookingAgent](src/agent.py) 每次只问模型一轮。Strands 叫 `reserve`，工具就记低今次嘅调用编号，停低呢一轮。助手睇到有新嘅调用，先会拎小林份表嘅确认号去登记。模型净係答「得咗」，名单一笔都唔会多。
4. [BookingStore](src/booking.py) 同 [BookingAgent](src/agent.py) 都係 Pydantic 模型。Lambda 将同一个 boto3 `Session` 交畀 Bedrock 同 BookingStore。BookingStore 收 Session 同表名，要用 DynamoDB 先由 `client` 属性攞客户端。登记同扣位喺同一笔事务做。原本张飞仲有效，重交同一份申请就攞返原编号，就算刚刚扣咗最后一个位都一样。
5. [OpenResty](tests/fixtures/proxy.py) 喺本机代理 HTTP。[超时测试](tests/test_recovery.py) 直接写 Lua，拣第一次写入前定写入后等 4 秒。写名单只等 2 秒。测试已关闭 AWS SDK 自动重试。

**本机边个跑模型？** [Floci](tests/fixtures/floci.py) 模拟 Lambda、Bedrock 同 DynamoDB 嘅 AWS 接口。Floci 会用 Docker 起 Python 3.14 Lambda，同埋将 Bedrock 请求转畀 llama.cpp 跑本机 Qwen。`model` 只问模型，唔执行工具。`words` 另外开一个只回文字嘅 Floci 做对照，证明收过一句回复都唔代表报咗名。

## 张飞用唔用得？退咗会点？

同一个 Lambda 处理报名、验飞同退飞。`confirmation_id` 认返同一份报名表。`booking_id` 係第一次登记成功之后收到嘅编号。验飞同退飞直接核对呢两个值，模型只可以用报名工具。

| 由边个做 | 交畀 Lambda 嘅资料 | 之后查到乜 |
| --- | --- | --- |
| 小林报名 | `{"confirmation_id":"lin","prompt":"我确认报名，帮我留一个位。"}` | 收到 `booking_id`，名单记住 `RESERVED`，空位由 10 变成 9 |
| 门口验飞 | `{"action":"check_in","confirmation_id":"lin","booking_id":"<收到嘅编号>"}` | `CHECKED_IN`。仲有 9 个空位。再扫或者退飞都会报错 |
| 小林未入场就退飞 | `{"action":"cancel","confirmation_id":"lin","booking_id":"<收到嘅编号>"}` | `CANCELLED`。空位由 9 变返 10。再退一次都係 10 |

后两行係两种选择。要试另一种，用另一份新申请。[验飞同退飞同时到](tests/test_tickets.py)嗰阵，两个 Lambda 各自处理一个动作。pytest 接受任何一边先成功，再独立查返张飞嘅状态同空位数。试埋[退位嗰步出错](tests/test_validation.py)，张飞都要保持有效。

**点解工具冇直接写名单？** [Strands 会将工具抛出嘅异常变成结果交返畀模型](https://strandsagents.com/latest/documentation/docs/user-guide/concepts/agents/hooks/)。所以由 [`submit`](src/agent.py) 喺工具交表之后先叫 `BookingStore.reserve`。工具入面嘅 `agent.cancel()` 只会停低今轮对话，唔会退飞。

**出错会点？** 第一次写名单等唔到回复，`run` 先会叫助手再试一次。第二次再超时，`ReadTimeoutError` 直接传到 Lambda。冇人叫过工具，模型就算话成功，都冇报名编号交到畀小林。[入口](src/handler.py) 会报 `BookingNotCompleted`。pytest 会睇 Lambda 嘅 `FunctionError` 同回复入面嘅 `errorType`。

| 情况 | 调用方见到嘅错误 |
| --- | --- |
| 新申请撞正满额 | `SoldOut` |
| 已经取消，旧报名表迟咗送到 | `BookingCancelled` |
| 编号唔啱、张飞用过，或者用已取消嘅飞入场 | `InvalidTicket` |
| 模型净係回咗句说话，冇叫报名工具 | `BookingNotCompleted` |
| 名单入面个编号格式有问题 | `ValidationError` |
| 空位记录唔见咗，或者 DynamoDB 冇交代取消事务嘅原因 | 保留原本嘅 `TransactionCanceledException` |

测试每次开新表。旧版记录冇 `status`，要复用旧名单，就要先按实际情况补返状态。呢个例子冇做旧数据迁移、身份认证或者实体闸机对接。

## 全套测试同报告

装咗 mise 可以跟香港站一样行 `mise run doctor`、`mise run init`、`mise run check`、`mise run`。想单独跑正常报名同满额，就用 `mise run test -- -q -k "test_one_confirmation_takes_one_seat or test_sold_out"`。只拣部分测试会照出覆盖报告，完整嘅 100% 检查用 `mise run`。整理格式用 `mise run format`。

如果用 uv，准备好环境之后就行下面几步。

```sh
uv run --locked ruff check src tests demo.py stage.py
uv run --locked ruff format --check src tests demo.py stage.py
uv run --locked pyright
uv run --locked --offline demo.py report
```

[20 个测试](tests/README.md) 里面，19 个经 Lambda，1 个单独问模型。预演量度到 `src` 152/152 条语句、18/18 个分支结果。`mise run` 生成 `output/htmlcov/index.html` 同 `output/coverage.json`，`demo.py report` 另存 `output/htmlcov/report/index.html`。打开 `src/booking.py`，撳 `return original_id` 旁边嘅 `3 ctx`，就见到边 3 个测试行过呢行。

**点解我觉得由第一日就以 100% 做目标咁抵？** 改完都要试，同一轮顺手记低漏咗边度。试吓[唔跑嗰 3 个重交嘅测试](presentation/demo-output.md#gap)，其余 17 个全部通过，覆盖率有 98.24%。打开报告，红色嗰行偏偏就係 `return original_id`。原来小林交完表收唔到回复，助手再交嗰阵会攞到咩编号，根本未试过。趁仲记得点解咁写就补返，下次再改，直接跑返同一套。

[改错咗派编号嗰行](presentation/demo-output.md#wrong)，覆盖率仲係 100%。20 个测试里面，17 个通过、3 个失败。登记之后超时再交、换个 Lambda 再交、两边同时交，呢 3 个测试都要求同一份报名表攞返同一个报名编号。助手派咗新编号，名单上面仲係旧嗰个，所以门口对唔上。

[净係改个方法名](presentation/demo-output.md#refactor)，20 个测试一行都冇改，全部通过。报名接口冇变，小林收到嘅编号同名单又对得上，测试就照旧用得。

呢次用本机接口、指定模型同几句固定问法。正式环境嘅身份权限、网络、成本、响应时间、模型表现同高峰负载，要另外验证。

## 听日个后端唔用 Python，仲试唔试得？

照旧交表、查名单、对编号。只要接口同资料格式冇变，pytest 就可以用返嗰几句检查。开服务同收覆盖率要配合返个后端。Go 同 Rust 编译时开，JavaScript（Node.js）同 Java 可以启动时开。[第 46–47 页嘅实跑方法](presentation/coverage.md)有两个细例子，编译一次，直接跑执行档就攞到记录。现场用 Python 3.14 跑一个 Lambda 重试测试，唔使装其他语言。
