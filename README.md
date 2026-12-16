# 用 AI 写代码，还是要测端到端

**AI 一日改五版，唔通你要人手验五次？**

假设你喺客户现场一脚踢，倾需求、改系统、验收都系你。小林报一个位，手机话成功。门口验飞，对唔到个编号。你会叫佢再报一次，定先查张名单？

人手会点试，pytest 就照住做。由报名入口交表，攞回执，再用主办方身份独立查名单。**小林确认 1 次，名单得 1 笔，10 个位剩 9 个，张飞同名单嘅编号要一样。** 改咗程序入面个方法名，呢几步都唔使改。用 AI 写普通应用，一样可以用呢套做法。

AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

[PowerPoint](presentation/agent-e2e-guangzhou.pptx) · [逐页讲稿](presentation/notes.md) · [上台提示](PRESENTER.md) · [本机实跑结果](presentation/demo-output.md) · [测试点写](tests/README.md) · [图标来源](presentation/NOTICE.md)

## 喺本机跑一次

先启动本机 Docker，装好 [uv](https://docs.astral.sh/uv/)。仓库暂时私有，获授权先可以 clone。已有副本就入项目目录行 `git pull --ff-only`。

```sh
git clone https://github.com/alex-au-922/agent-e2e-testing-with-pytest.git
cd agent-e2e-testing-with-pytest
uv sync --locked --python 3.14
uv run --locked demo.py prepare
```

第一次要联网攞依赖、镜像同 [Qwen3 1.7B Q8_0](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF)（约 1.83 GB）。[模型 fixture](tests/fixtures/bedrock.py) 核对 SHA-256，再由 llama.cpp 只读载入 `~/.cache/hkpug-agent-e2e/Qwen3-1.7B-Q8_0.gguf`。准备好会见到 `4 passed`。唔使 AWS 账号、模型密钥或者测试开关。

Floci 要用本机 Docker socket 开 Lambda。请喺自己信任嘅开发机用本机 Docker，确保 Docker 可以读到项目、临时目录同模型缓存。唔好将 socket 暴露畀其他人。第一次预演要留时间畀镜像构建，台上会复用 Docker 缓存。

## 试一次平时好难人手撞到嘅错

```sh
uv run --locked --offline demo.py book
uv run --locked --offline demo.py bug
uv run --locked --offline demo.py fix
```

| 跑边段 | 点解要睇 | 应该见到 |
| --- | --- | --- |
| [book](presentation/demo-output.md#book) | 正常交一次表 | 名单 1 笔，剩 9 位，编号对得上 |
| [bug](presentation/demo-output.md#bug) | 写完先超时，错版用每次都变嘅工具调用号认单 | 同一份申请扣咗两次，`assert 8 == 9`，pytest 退出码为 1 |
| [fix](presentation/demo-output.md#fix) | 同一条测试，用原本个确认号认单 | 工具行两次，名单 1 笔，剩 9 位，交返首次写入嘅编号 |

`bug`、`wrong` 同 `refactor` 喺临时副本改一行或改名，唔会郁你个工作目录。单独跑 `bug` 同 `wrong` 会保留 pytest 嘅失败退出码。[台上模式](stage.py) 会检查失败原因，唔会将随便一个错误当示范成功。

## 跟住一份报名表睇代码

1. [测试](tests/test_booking.py) 经 Lambda Invoke 交一份已确认嘅申请。测试用另一条连接直查 DynamoDB。呢度验 API 到名单，冇模拟手机画面或者实体闸机。
2. [入口](src/handler.py) 跟香港站一样用 Lambda Powertools 嘅 `@event_parser` 验 [BookingRequest](src/models.py)，确认号同提示都唔可以留空。[Settings](src/settings.py) 从部署环境读表名同模型名。测试用嘅地址喺 [创建 Lambda](tests/fixtures/lambdas.py) 嗰阵传入。
3. [BookingAgent](src/agent.py) 将自己嘅 `reserve` 方法交畀 Strands。模型可以提议用工具，确认号由已验证嘅请求提供。超时后最多再试一次，冇攞到真实编号就唔会派飞。
4. [BookingStore](src/booking.py) 将登记同扣位放喺一次 DynamoDB 事务。确认号未登记过、有空位，先至一齐写。重复申请就读返第一次嗰个号。
5. [OpenResty](tests/fixtures/proxy.py) 喺本机代理 HTTP。[超时测试](tests/test_recovery.py) 直接写 Lua，拣第一次写入前定写入后等 4 秒。工具只等 2 秒，SDK 唔自动重试。

**本机边个跑模型？** [Floci](tests/fixtures/floci.py) 模拟 Lambda、Bedrock 同 DynamoDB 嘅 AWS 接口。Floci 会用 Docker 起 Python 3.14 Lambda，同埋将 Bedrock 请求转畀 llama.cpp 跑本机 Qwen。`model` 只问模型，唔执行工具。`words` 另外开一个只回文字嘅 Floci 做对照，证明收过一句回复都唔代表报咗名。

## 全套测试同报告

装咗 mise 可以跟香港站一样行 `mise run doctor`、`mise run init`、`mise run check`、`mise run`。想单独跑正常报名同满额，就用 `mise run test -- -q -k "test_one_confirmation_takes_one_seat or test_sold_out"`。只拣部分测试会照出覆盖报告，完整嘅 100% 检查用 `mise run`。整理格式用 `mise run format`。

如果用 uv，准备好环境之后就行下面几步。

```sh
uv run --locked ruff check src tests demo.py stage.py
uv run --locked ruff format --check src tests demo.py stage.py
uv run --locked pyright
uv run --locked --offline demo.py report
```

[14 个测试](tests/README.md) 里面，13 个经 Lambda，1 个单独问模型。预演量度到 `src` 101/101 条语句、8/8 个分支结果。`mise run` 生成 `output/htmlcov/index.html` 同 `output/coverage.json`，`demo.py report` 另存 `output/htmlcov/report/index.html`。打开 `src/booking.py`，点 `return original_id` 隔篱嘅 `3 ctx` 睇边三条测试行过。

[改错派飞编号](presentation/demo-output.md#wrong)之后，一样 100% 覆盖率，但有 3 个测试唔过。[改内部方法名](presentation/demo-output.md#refactor)之后，14 个测试一行都冇改，全部过晒。覆盖率帮你揾漏咗边段，断言先验到用户收到张飞用唔用得。

呢次用本机接口、指定模型同几句固定问法。正式环境嘅身份权限、网络、成本、响应时间、模型表现同高峰负载，要另外验证。
