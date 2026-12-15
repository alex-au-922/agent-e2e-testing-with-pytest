# 广州场台上提示

[PowerPoint](presentation/agent-e2e-guangzhou.pptx) · [逐页讲稿同按键](presentation/notes.md) · [预演输出](presentation/demo-output.md) · [安装](README.md)

**开场**　「如果 AI 帮你重写咗今日嘅报名系统，画面话成功，但系去到门口，点解名单有两个你？」

**一句带走**　「AI 帮我写少咗代码，但系小林入唔入到场，最后都要有人验。由用户入口试一次，再自己查名单、数空位、对回执。」

全套 48 页，冇隐藏页。预 25 分钟讲解同示范，另留 5 分钟答问。下面系目标时间，未计真人完整试讲。第 38 页已经讲完结论。时间紧就跳去第 47 页，终端到 `race` 时输入 `q`，可以省返 3 分 11 秒。

## 台上七次按 Enter

上台前喺项目目录开 `uv run --locked --offline stage.py`。终端会停低等你，页码同投影片一致。每次请大家先估，按 Enter 跑一段，睇清楚预期嘅输出先返 PowerPoint。第 11 页先逐步讲解代码，第 31 页先按两次畀大家见到重交嗰一步，第三下留返睇完终端先按。第 38 页可以一边跑一边讲中间三行。

| 预计开始 | 页 | 终端 | 台上问 | 要见到嘅结果 |
| --- | ---: | --- | --- | --- |
| 04:27 | 11 | [`book`](presentation/demo-output.md#book) | 净系见到成功，够唔够？ | 回执号对得上独立查到嘅编号。名单 1 笔，空位 10 → 9。 |
| 08:13 | 17 | [`model`](presentation/demo-output.md#model) | 叫人交表，算唔算交咗？ | 「确认」有工具请求，「查询」净系回文字。今次刻意唔执行，名单 0 笔。 |
| 13:00 | 25 | [`restart`](presentation/demo-output.md#restart) | 第一次收唔到飞，点知编号啱？ | 先抄低名单个号，重开收到同一个号。喺第 121 行按 1 ctx，睇返测试名。 |
| 16:15 | 31 | [`bug`](presentation/demo-output.md#bug) | 点解 10 个位变咗 8 个？ | 错版将重试当新申请。两个编号，名单 2 笔，剩 8 位。预期见到 assert 8 == 9。 |
| 18:07 | 34 | [`fix`](presentation/demo-output.md#fix) | 工具行两次，一定扣两次？ | 同一条测试，工具照样行两次。首次写入同回执同号，名单 1 笔，剩 9 位。 |
| 20:08 | 38 | [`wrong`](presentation/demo-output.md#wrong) | 派错飞，覆盖率会唔会跌？ | 特登派错飞，3 个测试唔过、11 个过。两份报告都系 100%。 |
| 23:44 | 46 | [`race`](presentation/demo-output.md#race) | 两个请求，应该派几多张飞？ | 争最后一位得一个人成功。同一份确认交两次，攞返同一个号，只扣一个位。 |

每一轮都会新开表，回执号都会重新生成。**只对同一轮嘅编号**。`bug` 同 `wrong` 系两次刻意改坏副本，单独运行会退出 1。`stage.py` 会核对预期嘅报错，再等下一段。见到其他错误就停，唔好当系示范成功。

## 上台之前

先开本机 Docker。第一次需要联网下载依赖、镜像同 Qwen3 1.7B Q8_0 模型档，模型档约 1.83 GB。已有副本先喺仓库根目录更新。新机器跟 [README](README.md) 用 GitHub clone，仓库暂时私有。唔使登入 AWS，亦唔使设环境变量。

```sh
git pull --ff-only
docker info
uv sync --locked --python 3.14
uv run --locked demo.py prepare
uv run --locked demo.py gap
uv run --locked demo.py report
uv run --locked demo.py restart
```

1. `prepare` 应该有 3 个测试过晒。`gap`、`report` 同 `restart` 会各自生成一份 HTML。三条逐条跑，同一个项目目录会共用原始覆盖档。
2. 开 `htmlcov/gap/index.html` 同 `htmlcov/report/index.html`，拣 `booking.py`，去第 121 行。左边冇行过，右边按 `1 ctx` 就见到 `test_fresh_process_recovers_booking_after_commit`。第 24 页系实跑截图。
3. 第 25 页示范 `restart` 后，开新生成嘅 `htmlcov/restart/index.html`。只跑一条测试，所以唔好用呢份报告讲全套覆盖率。第 35 页睇完整嘅 `report`。第 38 页对返 `htmlcov/wrong/index.html`。
4. 终端字放大，关通知。用 PowerPoint 放映，讲稿写咗几时按下一下。切去终端，开下面呢条，停喺 `book` 等第 11 页。

```sh
uv run --locked --offline stage.py
```

`--offline` 只限制 uv 联网。程式仍然要本机 Docker、缓存好嘅镜像同模型档。中途断咗可以用 `uv run --locked --offline stage.py --start fix`，将 `fix` 换成下一段嘅名。已经开紧就直接输入名。完整预演加 `--all`。现场开唔到就讲明睇返[预演记录](presentation/demo-output.md)，唔好用固定答案冒充模型。

## 每节开头点接

- **00:38　第 1 节，第 3 页**　改咗内部写法，点先知用户嘅结果冇变？先畀大家拣一个覆盖率，再问边一行可以唔试。
- **02:02　第 2 节，第 6 页**　请大家做门口验飞嗰个人。小林只确认过一次，名单上应该有几个小林？
- **03:37　第 3 节，第 9 页**　我点知助手真系交咗表？用平时嘅入口报一次，再自己查名单。
- **05:25　第 4 节，第 12 页**　想喺自己部机试，我要用返 AWS 接口、整迟一次回复、同埋知道边条测试行过指定一行。
- **13:51　第 5 节，第 26 页**　同样等唔到回复，有冇可能已经扣咗位？先估张表有几多笔，再拣边一刻制造超时。
- **17:08　第 6 节，第 32 页**　点样畀助手试第二次，又唔会当咗另一份申请？先对头一次写入嘅号，再数位。
- **19:25　第 7 节，第 36 页**　而家有份 100% 嘅报告。假如我每次重试都派错飞，呢个百分比会唔会跌？
- **21:15　Bonus，第 39 页**　两次交表一齐嚟。同一份申请交两次，同两个人争一个位，你会点派飞？

## 有人追问先开

| 页 | 追问 | 预演或加场 |
| ---: | --- | --- |
| 15 | 只开 Floci 默认回复会点？ | `uv run --locked demo.py words` |
| 24 | 抽起重开嗰条之后点揾返漏测？ | `uv run --locked demo.py gap` |
| 30 | 写之前、写之后都超时，两次有咩唔同？ | `uv run --locked demo.py timeouts` |
| 35 | 100% 点计，同边个测试行过第 121 行？ | `uv run --locked demo.py report` |
| 48 | AI 改咗写入方法个名，测试仲用唔用得？ | `uv run --locked demo.py refactor` |

- **模型同工具**　[pytest fixture](tests/test_booking.py) 开两个服务。Floci 接 Bedrock Converse 同 DynamoDB，llama.cpp 喺本机跑 Qwen。模型提出用 `reserve`。Strands 先可以叫 [Python 工具](agent_testing_demo/booking.py) 写名单。今次用固定版本同两句粤语，换模型、提示或者硬件要再验。
- **点解要开两个程式**　[测试嘅 book()](tests/test_booking.py) 用 `coverage run --context` 包住[报名命令](agent_testing_demo/__main__.py)。第一次写完就用 `os._exit(75)` 停低，pytest 仲可以查表。75 系今次自己约定嘅中断信号。coverage 嘅 `_exit` 补丁喺离开前储低资料，突然断电冇呢个保证。
- **边个重试**　[OpenResty](tests/openresty/nginx.conf) 用 [Lua](tests/openresty/booking_fault.lua) 拖住回复 4 秒，DynamoDB 客户端等 2 秒就话超时。SDK 一次请求只试一次。工具话结果未明，应用先准模型再拣一次。确认号由应用保管，回执号由工具直接交返。
- **最后一位**　同一笔 DynamoDB 交易有两条条件。一条验确认号未用过，另一条验仲有位。任何一条唔成立就两样都唔写。之后如果揾得返同一份确认，派返旧飞。争唔到位又冇自己嘅记录，就唔派飞。并发测试验最后结果，冇声称两份请求同一毫秒到达。

**收尾**　「听朝叫 AI 改代码之前，拣一件做两次就会出事嘅嘢。试吓整迟一次回复，由用户入口再交，自己查返佢真系做咗几次。」
