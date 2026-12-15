# 广州场台上提示

[PowerPoint](presentation/agent-e2e-guangzhou.pptx) · [逐页讲稿同按键](presentation/notes.md) · [预演输出](presentation/demo-output.md) · [安装](README.md)

**开场**　「假设你系负责交付嘅 FDE。仲有十分钟开场，客户打嚟话，门口排紧队，小林部手机话报名成功，但张名单冇呢个编号。佢问你，要唔要叫小林再报一次？」

第 2 页按一下先出客户嗰句，畀台下拣。呢个系假设场景。Demo 验报名、扣位同编号，冇接真实闸机，亦冇用客户资料。

**一句带走**　「AI 帮你写完代码，客户出事会打畀你。趁未交货，将最怕出事嗰一步喺本机做一次。下次再改，就有同一条测试帮你验。」

全套 48 页，冇隐藏页。预 25 分钟讲解同示范，另留 5 分钟答问。下面系目标时间，未计真人完整试讲。第 38 页已经讲完结论。时间紧就跳去第 47 页，终端到 `race` 时输入 `q`，可以省返 3 分 11 秒。

## 台上七次按 Enter

上台前喺项目目录开 `uv run --locked --offline stage.py`。终端会停低等你，页码同投影片一致。每次请大家先估，按 Enter 跑一段，睇清楚预期嘅输出先返 PowerPoint。第 11 页先逐步讲解代码，第 31 页先按两次畀大家见到重交嗰一步，第三下留返睇完终端先按。第 29 页先睇 Python，第二下畀观众睇到 Nginx，第三下先出 Lua。第 38 页可以一边跑一边讲中间三行。第一下睇报告，第二下先答返门口。

| 预计开始 | 页 | 终端 | 台上问 | 要见到嘅结果 |
| --- | ---: | --- | --- | --- |
| 04:24 | 11 | [`book`](presentation/demo-output.md#book) | 净系见到成功，够唔够？ | 回执号对得上独立查到嘅编号。名单 1 笔，空位 10 → 9。 |
| 08:04 | 17 | [`model`](presentation/demo-output.md#model) | 叫人交表，算唔算交咗？ | 「确认」有工具请求，「查询」净系回文字。今次刻意唔执行，名单 0 笔。 |
| 12:38 | 25 | [`restart`](presentation/demo-output.md#restart) | 第一次收唔到飞，点知编号啱？ | 先抄低名单个号，重开收到同一个号。喺第 121 行按 1 ctx，睇返测试名。 |
| 16:08 | 31 | [`bug`](presentation/demo-output.md#bug) | 叫小林再报一次，边个会冇位？ | 错版将重试当新申请。两个编号，名单 2 笔，剩 8 位。预期见到 assert 8 == 9。 |
| 18:00 | 34 | [`fix`](presentation/demo-output.md#fix) | 工具行两次，一定扣两次？ | 同一条测试，工具照样行两次。首次写入同回执同号，名单 1 笔，剩 9 位。 |
| 20:01 | 38 | [`wrong`](presentation/demo-output.md#wrong) | 剩 9 位，覆盖率 100%。你敢唔敢交？ | 1 笔，剩 9 位。名单同回执唔同号。覆盖率仲系 100%，但 3 个测试唔过，呢版唔交。 |
| 23:37 | 46 | [`race`](presentation/demo-output.md#race) | 两个请求，应该派几多张飞？ | 争最后一位得一个人成功。同一份确认交两次，攞返同一个号，只扣一个位。 |

每一轮都会新开表，回执号都会重新生成。**只对同一轮嘅编号**。`bug` 同 `wrong` 系两次刻意改坏副本，单独运行会退出 1。`stage.py` 会核对预期嘅报错，再等下一段。见到其他错误就停，唔好当系示范成功。

## 三个容易讲漏嘅位

- **第 23–25 页**　[写入成功之后](agent_testing_demo/booking.py#L119)，第 121 行喺派飞之前停机。观众要睇嘅系重开时攞唔攞得返原本嘅编号。报告只答到边条测试行过呢度。
- **第 28–31 页**　用手指住同一个 `timeout-after-commit`。先喺 [pytest 入面拣](tests/test_booking.py#L254)，[写入设置档](tests/test_booking.py#L111)，[挂入代理](tests/test_booking.py#L127)。[OpenResty 收到请求](tests/openresty/nginx.conf#L25) 会叫 [Lua 读设置](tests/openresty/booking_fault.lua#L1)。第一次报名写入，先交畀 Floci，再等 4 秒。工具等 2 秒已经放弃。第 30 页对照写入前超时，第 31 页先跑写入后超时嘅错版。
- **第 38 页**　等 `stage.py` 打出「名单编号」同「回执编号」，请大家读尾几位。张名单剩 9 位仲系派错飞。答客户「请前台核对原本份申请，认清楚系小林就补返原本张飞。唔好再开一张新单。」答团队「呢版唔交。改好之后，照跑返同一条测试。」门口处理系情境建议，示范只验证编号同写入结果。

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

- **00:50　第 1 节，第 3 页**　十分钟后开场。你会叫小林再报一次，定叫佢等？两句说话都可能累到人。点样喺交付前先试过一次？
- **02:12　第 2 节，第 6 页**　请大家做门口验飞嗰个人。小林只确认过一次，名单上应该有几个小林？
- **03:39　第 3 节，第 9 页**　我点知助手真系交咗表？用平时嘅入口报一次，再自己查名单。
- **05:22　第 4 节，第 12 页**　想喺自己部机试，我要用返 AWS 接口、整迟一次回复、同埋知道边条测试行过指定一行。
- **13:26　第 5 节，第 26 页**　客户话「等极都冇回音」。可能张表根本未送到，亦可能已经扣咗位。点样喺本机令两样嘢都试到？
- **17:01　第 6 节，第 32 页**　点样畀助手试第二次，又唔会当咗另一份申请？先对头一次写入嘅号，再数位。
- **19:18　第 7 节，第 36 页**　头先 14 个测试都过晒。如果将回执嘅编号改错，100% 覆盖率会唔会跌？谂返开场个电话。
- **21:08　Bonus，第 39 页**　两次交表一齐嚟。同一份申请交两次，同两个人争一个位，你会点派飞？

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

**收尾**　「听日返到公司，拣一件做两次就会出事嘅嘢。试吓整迟一次回复，由用户入口再交，自己查返佢真系做咗几次。就算你写紧普通网站都用得。」
