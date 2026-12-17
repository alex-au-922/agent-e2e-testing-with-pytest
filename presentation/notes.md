# 用 AI 写代码，还是要测端到端

[PowerPoint](agent-e2e-guangzhou.pptx) · [台上提示](../PRESENTER.md) · [本机预演](demo-output.md)

50 页连示范预 22 分钟，留 3 分钟机动同 5 分钟答问。第 18、28 页各用 40 秒睇 code，唔使跑测试。第 37 页先跑一次重交测试。赶时间就直接喺投影片揭答案。每页时间由封面开始计，页内按键唔计翻页。

## 第 01 页　用 AI 写代码，还是要测端到端

**00:00–00:11**　直接讲，唔使按键　AI 帮手写任何一个系统，都要由用家嗰边试清楚。

大家好，我係 Alex。AI 帮我写 code，我最关心嘅係，改完之后，个客仲用唔用到？今日用一个报名系统做例子。

**台上**　讲完就入场景。AI 帮手写程式、报名助手帮人交表，係两件事。

**对照**　AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

## 第 02 页　仲有十分钟就开场，明明有门票，点解入唔到？

**00:11–00:41**　页内按 1 下　做呢套系统嘅人，要答得出叫人再报一次会有咩后果。

我平时喺香港搞 Python 聚会。试吓当你係帮主办方做报名系统嘅驻场工程师，即係 FDE，Forward Deployed Engineer。仲有十分钟开场，门口打嚟。「小林手机有张飞，但个编号喺名单搵极都搵唔到。不如叫佢报多次？」如果佢一早报咗名，咁会唔会用多咗个位？

**台上**　相片係讲者本人。先讲明係假设，按一下先读主办方个问题。门票用嚟讲故事，程式实际交返报名编号。

**对照**　假设嘅客户现场。tests/test_tickets.py 验证验飞接口，冇模拟手机画面同实体闸机。

---

## 第 03 页　点解要喺自己部机做端到端测试？覆盖率有 100% 就够？

**00:41–00:49**　直接讲，唔使按键　每次改完都想快啲试，又想知有冇漏。

如果次次改完都要由报名试到去对名单，点样先可以快啲？同埋，试到几时先算够？

**台上**　讲完两个问题就翻页。

## 第 04 页　个客问我「你哋成 team 有几多人㗎？」

**00:49–01:25**　页内按 3 下　做 FDE 由写到试都要一脚踢。将重复验收嗰几步交畀电脑，先至跟得上改动。

做 FDE，要同个客倾做乜，写完又要自己部署、自己试。个客问我，你哋成 team 有几多人㗎？我就谂起四哥。写 code 嗰个、负责 deploy 嗰个、做 testing 嗰个，全部都係我……一个人。最攞命係，AI 一日帮我改五次，我又要人手试五次？我第一次试，已经知道要报名、查名单、对编号。将呢几步写成一个测试，下次改完就喺自己部机跑。

**台上**　睇清楚原图先按第一下，讲到「我」停半秒。第二下揭「一个人」。第三下讲点解要将人手验收嗰几步写低。

**对照**　《少林足球》（2001）谢贤饰演强雄。原图来自香港01，右边係今次分享改写嘅对白。 · [global.hk01.com](https://global.hk01.com/开罐/60371759/谢贤离世-网民难忘-少林足球-迷因-赞四哥型到89岁-有边个得) · 一日改五次係举例。第 34、37 页会用同一个测试对照改动前后。

## 第 05 页　点解我会追到 100% 代码覆盖率？

**01:25–01:54**　页内按 2 下　跑验收测试嗰阵顺手量覆盖率，趁仲记得点解咁写就补返漏咗嘅情况。

我想自己写嗰部分，行行代码、每个分支都试到。譬如仲差一行，偏偏嗰行就係小林再交表嗰阵，负责攞返个报名编号。横掂都要跑测试，顺手记埋边行未行过。趁我仲记得点解咁写，依家补就最悭时间。呢个就係我追一百巴仙嘅原因。就算行齐晒，又点知小林张门票用唔用得？

**台上**　先问漏咗嗰一行有几紧要。第一下讲点解值得即刻补，第二下问小林张飞用唔用得，带入黑箱测试。

**对照**　pyproject.toml · tool.coverage.run · demo.py · report、wrong

---

## 第 06 页　点解要做黑箱测试？你平时会点试个报名系统？

**01:54–02:01**　直接讲，唔使按键　先由用家角度讲清楚，做到点先算报到名。

唔使睇代码住。假设我而家交个报名系统畀你，你会点试？

**台上**　停一停，等大家讲一两个步骤。

## 第 07 页　黑箱测试，就係照你平时咁试

**02:01–02:34**　页内按 2 下　黑箱测试由用家嗰边出发。报名同查名单嘅接口照旧，改咗内部做法都可以重用。

我会先扮小林，报一个位，收张飞。跟住扮主办方入后台，搵返个编号，顺便睇吓十个位係咪剩返九个。由交表试到查名单，就係端到端。我试嗰阵，唔使知里面叫过边个函数，呢个叫黑箱。换成 pytest，照做呢几步。只要交表同查名单嘅接口照旧，AI 改咗入面点写，我都用得返个测试。 最后我会连门口扫飞同退飞都试埋。

**台上**　第一下将下面嗰行逐步对返上面。第二下对空位同编号，讲清楚点解改完都试得返。今次由报名接口试到名单，冇模拟手机画面。

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat · tests/fixtures/dynamodb.py · seats、bookings_table

## 第 08 页　今次由 AI 助手代小林报名，几时先扣位？

**02:34–03:16**　页内按 3 下　搞清楚边个决定用工具，边个真係改到份名单。

小林话「我确认报名，帮我留一个位。」Lambda 入面嘅 Strands 助手经 Bedrock 问模型下一步做乜。模型提议用 reserve。依家仲有十个位。助手叫咗工具，报名程式先会拎小林份表去登记。BookingStore 将登记同扣位一齐写入 DynamoDB。两样都做得成，先会由十个位变九个。小林攞到嘅编号，应该喺名单搵得到。

**台上**　第一下停喺模型，问仲有几个位。第二下指住报名程式，讲工具交表，程式登记。第三下对小林收到嘅编号。

**对照**　src/handler.py · handle · src/agent.py · BookingAgent.run、reserve、submit · src/booking.py · BookingStore.reserve

---

## 第 09 页　唔连 AWS，点试成个报名流程？用 Floci 喺自己部机试

**03:16–03:23**　直接讲，唔使按键　想成条路一齐试，要有程式可以用嘅模型同名单。

下下都要将程式摆上 AWS 先试得？我想喺自己部机改完就试，所以用 Floci。

**台上**　翻页对返头先嗰三个 AWS 服务。

## 第 10 页　Floci 点样喺你部机模拟 AWS？

**03:23–03:55**　页内按 3 下　Floci 喺本机提供三个 AWS 接口。Qwen 建议用工具，报名程式负责写入名单。

pytest 扮小林交表，经 Floci 嘅 Lambda 接口，用 Docker 开个容器跑报名助手。上面，助手经 Bedrock 接口问模型，实际答佢嘅係我部机用 llama.cpp 跑紧嘅 Qwen3 1.7B。下面，报名工具将资料写入 DynamoDB。绿色条线呢？pytest 自己查名单，睇吓有冇小林。

**台上**　先由左边讲到 Lambda。第一下指上面条路，Qwen 提议点做。第二下指下面，报名程式先会写入名单。第三下指绿色条线，由 pytest 查返实际结果。

**对照**　src/handler.py · handle · tests/fixtures/lambdas.py · booking_functions · tests/test_booking.py · lambda_client.invoke、dynamodb_client.scan · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · Qwen 图标 © 2023 LobeHub，MIT 许可见 presentation/NOTICE.md

## 第 11 页　交一次表，pytest 点样验收？

**03:55–04:34**　页内按 3 下　张表用一行记空位，另一行记小林嘅报名。所以得一笔报名，读张表就会见到两行。

平时我会点试？扮小林交表，跟住企喺主办方嗰边查名单。pytest 都係咁。你估一个人报名，点解张表有两行？原本有一行记空位，小林报咗名就多一行。最后睇三个数，得一笔报名、剩九个位，仲要对埋小林收到嘅编号同名单嗰个。

**台上**　按三下，交表、查表、核对。指住最下面同一轮预演嘅两个编号。投影片只列开头 8 个字，测试会对晒成个编号。

[预演记录](demo-output.md#book)

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat。节录交表、读表同核对结果，略去准备、解码同拆出空位及编号嘅代码。 · presentation/demo-output.md · book

---

## 第 12 页　Floci、OpenResty 同 coverage.py 各自帮我哋试啲咩？

**04:34–04:42**　直接讲，唔使按键　本机试到报名，再试收唔到回复同搵出漏咗边段冇试嘅代码。

正常报名试到喇。点样可以次次都试到断线？仲有，头先个测试行过边几行代码？

**台上**　讲完就翻页，将问题对返三样工具。

## 第 13 页　喺本机试报名助手，要用边三样工具？

**04:42–05:09**　页内按 2 下　Floci 畀程式用 AWS 接口，OpenResty 拖慢回复，coverage.py 记低边个测试行过边行。

Floci 畀我喺本机试报名。想试「扣咗位又收唔到回复」，就用 OpenResty 加几行 Lua，叫佢迟啲先覆。想知边个测试行过派飞嗰行，就睇 coverage.py。点样开齐呢啲服务？

**台上**　由上至下讲。每次按一下先讲下一行。后面先讲点写 Lua。

**对照**　tests/fixtures/floci.py · tests/fixtures/proxy.py · tests/fixtures/lambdas.py · pyproject.toml · tool.coverage.run

## 第 14 页　跑 20 个测试，次次都要重开 Floci？

**05:09–05:36**　页内按 2 下　开一次 Floci 同模型，每个测试有自己嘅名单。

跑二十个测试，唔通要等个模型载入二十次？我用 session fixture 开 Floci 同模型，成轮跑完先关。服务可以共用，名单就每次开张新嘅。试正常报名，放十个位。试满额，就由零个空位开始。

**台上**　第一下指住成行 session fixture，第二下指 with 同 yield。呢度共用负责报名嘅 Floci。另有一个对照测试单独开 Floci，只用佢默认嘅文字回复。

**对照**　tests/fixtures/floci.py · floci_container。节录共用服务嘅开关，略去镜像摘要、容器名、端口、代理设置同健康检查。 · tests/fixtures/bedrock.py · model_container、model_internal_url · tests/fixtures/dynamodb.py · seats、bookings_table · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · tests/fixtures/dynamodb.py · bookings_table、seats。每个测试开一张新表，预设有 10 个空位。

## 第 15 页　两个地址，点解查到同一份名单？

**05:36–06:01**　页内按 2 下　电脑同容器用嘅地址唔同，连到嘅係同一份名单。

左边，pytest 喺电脑用 Docker 分配嘅端口。右边，Lambda 喺容器入面，用 Floci 个容器名同 4566。两边搵到嘅都係同一个 Floci。报名助手写完，pytest 就查得到。咁点将地址畀 Lambda？

**台上**　先指中间同一份名单。第一下讲左边 pytest 点连，第二下讲右边 Lambda 点连。两支箭嘴都指向 Floci，表示边个搵佢做咩。

**对照**　tests/fixtures/floci.py · floci_endpoint 用 get_container_host_ip() 同 get_exposed_port(4566)，floci_internal_url 用容器名同 4566。 · tests/fixtures/lambdas.py · booking_functions

## 第 16 页　Lambda 点知要连 Floci？

**06:01–06:29**　页内按 3 下　测试开 Lambda 嗰阵先畀佢本机地址，报名程式唔使改。

睇吓开 Lambda 嗰阵传咗啲咩。表名同模型名，报名程式用 pydantic-settings 读。个地址就畀 AWS SDK 用。下面两行，叫佢经 OpenResty，同埋只试一次。等阵见到交咗两次表，就知係助手自己再试。咁报名程式入面呢？

**台上**　第一下指表名同模型名。第二下指容器入面用嘅地址。第三下指 OpenResty 同 SDK 只试一次。呢啲设置由 pytest 开 Lambda 嗰阵传入。

**对照**　tests/fixtures/lambdas.py · booking_functions。环境节录，另有 Bedrock 单独地址同测试名。 · src/settings.py · src/handler.py · src/models.py · Request、BookingRequest、BookingResult · [docs.aws.amazon.com](https://docs.aws.amazon.com/sdkref/latest/guide/feature-ss-endpoints.html)

## 第 17 页　报名程式入面，使唔使写死 Floci 个地址？

**06:29–06:53**　页内按 2 下　测试畀地址，报名程式照用同一个 AWS SDK。

上面，开好个 Session，连埋表名交畀 BookingStore。下面，真係要写名单，就用呢个 Session 搵 DynamoDB。由头到尾都冇写死 Floci 个地址。咁个地址究竟喺边度传入去？我哋打开两个档案睇吓。

**台上**　第一下指住传入 Session 同表名嗰几行。第二下指住 client 调用。下一页停低，畀大家自己搵个地址。

**对照**　src/handler.py · handle · src/settings.py · Settings · src/booking.py · BookingStore.client。节录字段同方法，省略说明、model_config 同类型检查注释。 · tests/fixtures/lambdas.py · booking_functions

## 第 18 页　边一行将 Floci 个地址传畀 Lambda？

**06:53–07:33**　页内按 1 下　pytest 开 Lambda 嗰阵传入地址，报名程式唔使改。

畀几秒大家睇吓，两行 code 有边个名係一样嘅？喺 floci.py，pytest 用容器名同端口砌好个地址。睇返 lambdas.py，开 Lambda 嗰阵，就将同一个地址放入 AWS_ENDPOINT_URL。咁就可以用返原本嘅报名程式，喺自己部机试。问模型又点试呢？

**台上**　净係睇 code，唔使跑测试。停 5 秒，等大家搵相同嘅名。喺 Zed 由 floci.py 嘅 floci_internal_url（59–61 行）睇到 lambdas.py 嘅 AWS_ENDPOINT_URL（149 行）。返嚟按一下揭红框同答案。赶时间直接指住投影片两行讲。

```sh
open -a Zed tests/fixtures/floci.py tests/fixtures/lambdas.py
```

**对照**　tests/fixtures/floci.py · floci_internal_url，第 59–61 行 · tests/fixtures/lambdas.py · booking_functions，create_function 嘅 Environment，第 145–155 行

## 第 19 页　模型拣咗报名工具，小林报咗名未？

**07:33–07:56**　页内按 1 下　模型拣咗工具，下一步要由助手执行，名单先会变。

我话「帮我留一个位」，Qwen 就话要用 reserve。我话「净係问吓」，佢就用文字答。咁讲完第一句，仲有几个位？十个。助手要真係用工具登记成功，先会扣位。

**台上**　对比两句说话，等台下估完有几个位，按一下揭开查名单嘅结果。

[预演记录](demo-output.md#model)

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_stub.py · test_text_only_reply_cannot_complete_booking · src/agent.py · BookingAgent.run、reserve、submit · tests/fixtures/bedrock.py · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · [github.com](https://github.com/ggml-org/llama.cpp) · [strandsagents.com](https://strandsagents.com/docs/user-guide/concepts/tools/python-tools/)

## 第 20 页　小林收到编号，点解仲未有覆盖率报告？

**07:56–08:22**　页内按 2 下　报名完成，运行报名程式嘅容器仲等紧下一份表。测试要主动叫佢储低记录。

如果净係喺我部机开 coverage.py，就只係见到 pytest 点交表。处理报名嘅 Python 喺 Lambda 容器入面，覆完小林，仲会等下一份表。小林收到编号，个程式都未停。咁点样攞返份记录？

**台上**　由左读到右。第一下指住小林收到编号，第二下讲个容器继续等请求。今次讲一次正常报名。

**对照**　tests/test_booking.py · lambda_client.invoke · tests/fixtures/lambdas.py · lambda_image、booking_functions · src/handler.py · handle · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/lambda.md)

## 第 21 页　点样用 coverage.py 包住 Lambda？

**08:22–08:48**　页内按 2 下　喺 Docker 启动指令加 coverage run，再用 USR1 指定几时储存。

我用 AWS 嘅 Python 3.14 Lambda 镜像。下面个 awslambdaric 负责收表同叫 handle 做嘢。喺佢前面加 coverage run，开机就开始记。再加 save-signal，收到 USR1 就储低份记录。

**台上**　第一下指 coverage run 包住 Lambda 运行程序。第二下讲收到 USR1 先储存。开 Lambda 嗰阵，pytest 用 ImageConfig 指定 src.handler.handle。

**对照**　tests/fixtures/lambdas.py · lambda_image 入面嘅 Dockerfile。长指令分行展示，略去镜像摘要同安装依赖。 · tests/fixtures/lambdas.py · booking_functions 用 ImageConfig 指定 src.handler.handle。 · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)

## 第 22 页　删容器之前，点样攞返覆盖率记录？

**08:48–09:16**　页内按 3 下　容器仲运行紧，都可以先储低记录再删。

测试完，pytest 经 Docker 发 SIGUSR1 畀 Lambda 容器。等佢写好份记录，复制返自己部机，最后先删个容器。每个容器都有一份，合埋就有一份报告。咁点知每份记录係边个测试嘅？

**台上**　指住右边部电脑，跟住信号去左边，再跟份记录返嚟。留意删容器排最后，测试失败都要收返记录。

**对照**　tests/fixtures/lambdas.py · lambda_image、_collect_coverage、booking_functions · pyproject.toml · parallel = true · mise.toml · test · demo.py · coverage combine

## 第 23 页　点知边个测试用过呢个 Lambda？

**09:16–09:36**　页内按 2 下　将测试名跟埋入 Lambda，记录就有名可以对。

pytest 喺 request.node.name 攞到个测试名，连埋今次用嘅参数。开 Lambda 嗰阵，就将个名放入 COVERAGE_CONTEXT。开两个 Lambda，两个都畀同一个名。

**台上**　第一下讲测试名点嚟。第二下讲开 Lambda 嗰阵放落 COVERAGE_CONTEXT。一个测试开两个容器，两个都记低同一个名。

**对照**　tests/fixtures/lambdas.py · test_function_name、booking_functions。节录创建时传入嘅测试名。 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 24 页　打开覆盖率报告，去边度睇测试名？

**09:36–09:55**　页内按 3 下　报告入面每一行都可以查返边个测试行过。

我哋只计 src 入面自己写嘅 Python 代码，连分支一齐计。想知边个测试行过边一行，喺 HTML 报告撳嗰行隔篱个数字就得。

**台上**　三下分别指住范围、测试名同网页设置。跟住用「换个 Lambda 再交同一份表」做例子。

**对照**　pyproject.toml · tool.coverage.run、tool.coverage.html · tests/fixtures/lambdas.py · 容器用 COVERAGE_FILE 指定 /tmp/coverage/.coverage，复制返本机先合并。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 25 页　两个 Lambda，点解报告得一个测试名？

**09:55–10:15**　页内按 3 下　换咗个 Lambda 继续试，份报告照样认得係同一个测试。

我扮小林收唔到回复，换个 Lambda 再交同一份表。两个容器各自留低一份记录，但都係同一个测试。合埋之后，份报告就见到一个名。

**台上**　由左至右跟住黄色标签。两个 Lambda 各自储低一份记录。佢哋都用同一个测试名，合埋之后就係 1 ctx。

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · tests/fixtures/lambdas.py · test_function_name、booking_functions · src/booking.py · BookingStore.reserve · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 26 页　17 个测试都过，点解仲有两行未试？

**10:15–10:40**　页内按 2 下　第 98 行读返原编号，第 99 行交返畀小林。

我先留起三个重交嘅测试。其余十七个都过晒，但读返原编号、交返畀小林呢两行仲係红色。加返换个 Lambda 重交嗰个测试，第 99 行就有个名。咁个编号啱唔啱？

**台上**　上面係第一份报告。第一下揭开第二份报告，第二下讲 1 ctx 即係一个测试。下一页对返嗰次预演嘅两个编号。

[预演记录](demo-output.md#gap)

**对照**　demo.py · gap、restart · output/htmlcov/gap 同 output/htmlcov/restart · src/booking.py 第 99 行。全套报告显示 3 个 context。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 27 页　换个 Lambda 再交，攞唔攞得返原本个编号？

**10:40–11:01**　页内按 1 下　第二个 Lambda 认得同一份表，交返名单上面原本个报名编号。

睇中间，两个容器唔同。睇右边，重交收到嘅编号，同第一次喺名单查到嗰个一样。换咗个助手都认得，因为张名单仲喺度。咁头先份报告，又点认得个测试？

**台上**　先指住两个容器，再对右边两个报名编号。按一下睇埋人数同空位。跟住开返头先嗰份 lambdas.py。

[预演记录](demo-output.md#restart)

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · presentation/demo-output.md · restart · output/htmlcov/restart · src/booking.py 第 99 行

## 第 28 页　份报告点知边个测试行过第 99 行？

**11:01–11:41**　页内按 1 下　pytest 传入测试名，coverage.py 记低佢行过边几行。

头先撳开「1 ctx」，我哋见到换个 Lambda 再交表嗰个测试名。睇吓呢两个档案，边个名两边都有？pytest 开 Lambda 嗰阵，将测试名放入 COVERAGE_CONTEXT。coverage.py 读返个名，就记低呢个测试行过第 99 行。下次想知边个测试试过重交，就撳开嗰行睇。

**台上**　净係睇 code，唔使跑测试。停 5 秒，等大家搵同一个名。喺 Zed 指住 lambdas.py 第 153 行，再睇 pyproject.toml 第 39 行。返嚟按一下揭红框同答案。赶时间直接用投影片。有人问先睇 request.node.name（109 行）同 show_contexts（51 行）。

```sh
open -a Zed tests/fixtures/lambdas.py pyproject.toml
```

**对照**　tests/fixtures/lambdas.py · test_function_name 同 booking_functions，第 109、153 行 · pyproject.toml · tool.coverage.run 同 tool.coverage.html，第 39、51 行 · src/booking.py · BookingStore.reserve，第 99 行 · presentation/demo-output.md · restart

---

## 第 29 页　小林等唔到回复，到底报咗名未？用 OpenResty 试两种超时

**11:41–11:49**　直接讲，唔使按键　同样係等唔到回复，可能报咗名，亦可能未报。

头先係我特登唔睇个回复，再交一次。今次等个助手自己试。如果佢等极都收唔到回复，可唔可以当小林未报过名？

**台上**　请大家估下，冇回复可唔可以当报名失败。

## 第 30 页　几时要再交一次？几时应该停？

**11:49–12:12**　页内按 1 下　同样係超时，第一次可能已经扣咗位。再交同一份表，最后都只可以扣一个位。

新申请撞正满额，就要话冇位。已经报咗名嗰个再交，就算佢订咗最后一个位，都要攞得返张飞。如果超时，可能登记咗，亦可能未。助手只会再试一次。点样次次都试到呢两种情况？

**台上**　第一行係新申请，抛出 SoldOut。最后一行保留 ReadTimeoutError。按一下框起中间两行，两种情况各自由十个空位开始。

**对照**　tests/test_booking.py · test_sold_out_booking_leaves_no_record_or_receipt · tests/test_recovery.py · test_retry_reserves_one_seat、test_two_timeouts_stop_without_a_receipt · src/agent.py · BookingAgent.run、submit · tests/test_concurrency.py · test_two_lambdas_submit_the_same_confirmation · src/handler.py · 冇提出留位就报 BookingNotCompleted · src/booking.py · BookingStore.reserve

## 第 31 页　点样每次都试到「扣咗位，收唔到回复」？

**12:12–12:41**　页内按 2 下　OpenResty 用 Lua 拖慢第一次写入或者回复。pytest 另行查名单，核对实际结果。

人手试，你可以试足一日都撞唔到登记完先至超时。我喺报名程式同 DynamoDB 中间放个代理，叫 OpenResty。佢可以行 Lua 呢种程式语言。用几行 Lua，就拣到係份表迟啲交，定係登记完先拖慢个回复。下面条线就畀 pytest 直接查名单，唔经呢个代理。

**台上**　第一下指住 pytest 直接查表，第二下指住两种情况嘅参数。同一个测试，用两种情况各跑一次。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat · tests/fixtures/proxy.py · fault_proxy_image、fault_lua、fault_proxy_container · [openresty.org](https://openresty.org/en/)

## 第 32 页　点样指定喺登记前定登记后超时？

**12:41–13:14**　页内按 2 下　pytest 先拣登记前定登记后超时，OpenResty 收到请求先行 Lua。

上面係准备。头先我拣咗登记前定登记后超时，pytest 就将嗰个值写落 fault.lua。写完重开今次测试嘅 OpenResty，等佢准备好。去到呢度，小林仲未交表。下面係真係交表嗰阵，OpenResty 收到请求就行呢份 Lua。要拖慢嗰四秒，係呢个时候先发生。

**台上**　第一下指住 fault 由上页个参数填入，重启代理之后等 /health 回 200。第二下指住 access_by_lua_block，讲收到请求先执行。每条测试有自己嘅档案。

**对照**　tests/test_recovery.py · fault_lua.write_text、restart 同 HttpWaitStrategy。节录，下一页展开 Lua。 · tests/fixtures/proxy.py · fault_proxy_image 嘅 nginx.conf、fault_lua 同 fault_proxy_container

## 第 33 页　登记前超时　再交先扣位，最后剩 9 个位

**13:14–13:41**　页内按 3 下　第一次冇交到份表，第二次先至真係扣位。

左边呢行 Lua 拦住第一份表，等四秒，都冇交去 Floci。程式等到两秒就当超时。张表未交到，仲有十个位。助手再交，今次先至登记成功，十个变九个。

**台上**　第一下讲只拦住第一次写入。第二下讲程式等两秒，OpenResty 拖四秒，名单仲有十个位。第三下先讲再交嘅结果。两次请求可以有一段时间重叠。

[预演记录](demo-output.md#timeouts)

**对照**　tests/test_recovery.py · timeout-before-commit。Lua 节录，略去只拦第一次写入嘅判断、日志同登记后拖慢回复嘅部分。 · src/booking.py · BookingStore.client，read_timeout=2 · tests/fixtures/lambdas.py · AWS_MAX_ATTEMPTS = 1

## 第 34 页　登记后超时　第一次已经扣咗位

**13:41–14:13**　页内按 3 下　今次特登将重交当新报名。第一次已经扣咗一个位，重交再扣多一个，pytest 即刻报错。

今次畀份表去到 Floci，先拖慢个回复。已经扣咗一个位，但助手等唔到，再交多次。大家估吓剩几个位？我预演嗰阵特登整错一行，pytest 话应该有九个，实际只得八个。明明只撳过一次，点解会扣两次？

**台上**　先揭开登记成功，再揭开超时。畀台下估吓剩几个位，第三下先揭开 8 同 9，指住预演嘅断言。

[预演记录](demo-output.md#bug)

**对照**　tests/test_recovery.py · 登记后超时嘅 Lua 节录。略去读取请求同写入日志，合并请求参数做一行。 · demo.py · bug 喺副本用 self._call_ids[-1] 取代 self.confirmation_id。 · presentation/demo-output.md · bug

---

## 第 35 页　同一份表交两次，点样认得係同一次报名？

**14:13–14:21**　直接讲，唔使按键　要分清楚係同一份申请再交，定有人新报名。

一份表，一个确认号。叫两次工具，有两个调用编号。应该信边个？

**台上**　请台下估吓，应该用边个编号认返份表。

## 第 36 页　认返同一份报名表，要用边个编号？

**14:21–15:03**　页内按 2 下　交两次表，工具嘅调用编号有两个。认返同一份表，要用确认号。

上面头几行，助手问完模型，睇吓有冇新嘅工具调用。净係答咗一句说话，程式就唔会写名单。睇红框，呢度个负一即係拎最后一次调用嘅编号。第一次交表，十个位变九个。超时再交，调用编号变咗，程式以为又多一份报名，剩返八个。下面改用小林撳确认嗰阵份表嘅确认号。同一份表再交，确认号冇变，就可以攞返第一次登记嗰个报名编号。

**台上**　第一下讲每次叫工具都有新编号。第二下揭开份表嘅确认号。问「测试一行都唔改，今次会唔会过？」下一页先至即场试。

**对照**　src/agent.py · BookingAgent.submit 节录。reserve 记低工具调用编号，submit 用份表嘅确认号写入名单。 · demo.py · variant 嘅 bug 同正常版只差写入时用边个编号。 · src/booking.py · BookingStore.reserve · tests/test_recovery.py · test_retry_reserves_one_seat

## 第 37 页　改用份表嘅确认号，仲会唔会扣多一个位？

**15:03–15:53**　页内按 1 下　沿用同一个测试，改返报名程式。助手交咗两次表，只扣一个位。

头先剩八个。今次只改报名程式，用返份表嘅确认号，测试一行都冇改。等佢跑嗰阵，大家估吓，叫两次工具，会多咗几笔报名？睇返结果，得一笔，仲有九个位。第一次登记同重交收到嘅编号都一样。

**台上**　全场净係呢度转去终端，按一次 Enter。指住工具执行 2 次、名单 1 笔、剩 9 个位，再对两个编号。返投影片按一下揭结果。赶时间就唔使切画面，按一下讲「畀大家睇返我预演嗰次，工具叫咗两次，名单得一笔，仲有九个位。」

[预演结果](demo-output.md#fix)　[上台前准备](../PRESENTER.md)

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat[timeout-after-commit] · presentation/demo-output.md · bug、fix

## 第 38 页　由 98.24% 到 100%，补返边个情况？

**15:53–16:24**　页内按 1 下　补返三个测试，就试到读返原编号、再交返畀小林嗰两行。

头先嗰个测试只试咗登记之后超时。呢度两份报告係我事先跑好嘅。上面十七个都过，但冇试攞返原编号。加返下面三种重交情况，二十个都过，覆盖率先有一百巴仙。咁係咪就交得畀客户？

**台上**　先指住 17 同 20，再按一下，讲返第 99 行嗰三个测试。1 ctx 係头先单独跑嗰个，3 ctx 係完整报告。

[预演记录](demo-output.md#report)

**对照**　pyproject.toml · source = ["src"] · demo.py · report · output/htmlcov/report/index.html · 20 个测试，其中 19 个用 Lambda · presentation/demo-output.md · gap、report 两轮 TOTAL。

---

## 第 39 页　代码覆盖率有 100%，你敢唔敢交畀客户用？

**16:24–16:32**　直接讲，唔使按键　就算每行都行过，都要答返客户最关心嘅问题。

假设啱啱个报告係你嘅，个客问你，听朝开畀人报名，得未？你仲想试啲咩？

**台上**　等台下举一个例子。

## 第 40 页　交畀客户之前，仲有咩要试？

**16:32–16:56**　页内按 1 下　想知几千人一齐用顶唔顶得顺，要做压力测试。呢次只验证咗本机嘅行为。

个客问，几千人一齐报名顶唔顶得顺？我会答，未试过。两个人争最后一个位，同几千人一齐入嚟係两回事。负载、权限、正式模型都要另外试。至于小林张飞用唔用得，本机已经试得到。

**台上**　先答容量仲未试过。讲完两行，按一下讲做压力测试要睇啲咩。翻页返去开场嗰个电话。

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_recovery.py · test_retry_reserves_one_seat · 今次只用本机模型同本机 AWS 接口，冇做正式环境测试。 · tests/test_concurrency.py · 两个 Lambda 争最后一个位。

## 第 41 页　小林明明报咗名，点解仲入唔到场？

**16:56–17:28**　页内按 2 下　净係数人数同空位，睇唔出小林收到嘅编号啱唔啱。

返到开场，小林有张飞，点解入唔到场？我预先试咗另一个错版。重交之后都仲有九个位。睇门口份名单，编号係 6667 开头。小林收到嗰个，12f4 开头。原来重交嗰阵派咗个新编号畀佢。净係数人头就会漏咗。边句断言先捉到？

**台上**　用同一轮预演嘅结果。第一下对比名单同门票嘅编号，第二下问边句断言捉到个错。

[预演记录](demo-output.md#wrong)

**对照**　demo.py · wrong。喺临时副本将 return original_id 改成 return booking_id。 · presentation/demo-output.md · wrong。登记后超时嗰次预演嘅两个编号。 · tests/test_recovery.py · test_retry_reserves_one_seat。门票代表回传嘅报名编号。

## 第 42 页　覆盖率有 100%，pytest 点解仲会报错？

**17:28–17:56**　页内按 3 下　coverage.py 睇边行执行过，pytest 帮你对返个结果係咪用户想要嘅。

第一句问，仲有冇九个位？有，过。第二句问，小林攞住嗰个编号，名单上面有冇？冇，呢度就捉到喇。呢个错版覆盖率一样有一百巴仙，但三个测试都过唔到，因为佢哋都有对编号。

**台上**　第一下睇空位，第二下框出对编号嗰句，第三下睇错版预演结果。跟住返去正常版，睇验飞。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat[timeout-after-commit]。节录两句断言。 · presentation/demo-output.md · gap、wrong。 · demo.py · wrong 同时保留 pytest 退出码同覆盖率报告。

## 第 43 页　同一张飞扫两次，放几个人入场？

**17:56–18:21**　页内按 2 下　有张真飞都只可以入一次场。验完飞，仲要睇名单同空位。

换返个啱嘅编号，小林就入到场。咁佢将张飞截个图，传畀朋友呢？再扫同一个编号，系统知道张飞用过，唔放行。入咗场仲退唔退得？都唔得。如果未入场呢？

**台上**　指住错编号。第一下用正确编号入场，第二下揭开重复扫飞嘅结果。测试经接口验飞，冇接实体闸机。

[预演记录](demo-output.md#tickets)

**对照**　tests/test_tickets.py · test_ticket_admits_one_person_once · src/models.py · CheckIn、CancelBooking · src/booking.py · BookingStore.check_in · presentation/demo-output.md · tickets

## 第 44 页　退飞掣撳咗两次，会唔会变咗 11 个位？

**18:21–18:51**　页内按 3 下　退两次都只退一个位。验飞同退飞撞埋一齐，只可以得一边成功。

未入场就可以退飞，九个空位变返十个。撳多次？都係十个。咁门口扫紧张飞，手机同时撳退飞呢？边个先都得，但只可以成功一次。验飞先就剩九个，退飞先就有十个。

**台上**　前两下跟空位数。第三下指住表，两种结果只可以出现一种。今次预演验飞先成功，仲有九个空位。

**对照**　tests/test_tickets.py · test_cancel_returns_one_seat_once、test_check_in_and_cancellation_cannot_both_succeed · tests/test_validation.py · test_failed_seat_return_keeps_the_ticket_valid · src/booking.py · BookingStore.cancel · presentation/demo-output.md · tickets

## 第 45 页　净係改个函数名，20 个测试照样过

**18:51–19:14**　页内按 2 下　内部改名，20 个测试一行都唔使改。

储存报名嗰个方法，我试过改名做 reserve_seat。小林照旧交表，门口照旧验飞。接口冇变，二十个测试一行都冇改，全部过晒。咁后端换埋另一种语言呢？

**台上**　第一下讲测试一行都冇改，第二下讲点解。改嘅係 BookingStore 个方法，畀模型拣嘅工具仲係叫 reserve。

[预演记录](demo-output.md#refactor)

**对照**　demo.py · refactor。只喺副本改 BookingStore.reserve 同调用佢嗰行。 · presentation/demo-output.md · refactor。

## 第 46 页　我平时唔係写 Python，今日学嗰套用唔用得着？

**19:14–19:50**　页内按 1 下　写测试同写后端可以用唔同语言。要睇后端行过边段代码，就喺后端开覆盖率。

用得。门口验飞，边会理个系统用咩语言写？只要接口同资料格式一样，pytest 照旧交表、查名单、对编号。换语言，打包同收覆盖率嘅方法就要跟住改。Go 同 Rust 编译嗰阵开，Node.js 同 Java 启动嗰阵开。咁编译完得返个执行档，点知边行冇试过？

**台上**　先答用得。指住编译同启动两种做法，按一下收结。时间紧，讲完呢页直接去第 48 页，留返总结。

**对照**　presentation/coverage.md · 四种语言嘅记录点攞。 · [go.dev](https://go.dev/doc/build-cover) · [nodejs.org](https://nodejs.org/api/cli.html#node_v8_coveragedir) · [www.jacoco.org](https://www.jacoco.org/jacoco/trunk/doc/agent.html) · [doc.rust-lang.org](https://doc.rust-lang.org/rustc/instrument-coverage.html)

## 第 47 页　譬如我写 Rust，编译完仲点睇覆盖率？

**19:50–20:30**　页内按 2 下　编译时加记录功能。用同一个执行档试两个情况，合并记录就知漏咗边行。

用 Rust 试返派编号嗰个例子。编译嗰阵开覆盖率，跑完个执行档，正常退出先有记录。第一次净係试新报名，十行只行咗八行。唔使再编译，用同一个执行档试埋重交，合埋两份记录，十行就齐晒。最抵係本身都要试佢派啱编号未，顺手就知仲漏咗咩。

**台上**　第一下加埋重交同合并结果，第二下睇记录点处理。冇跑 cargo test，亦冇喺程序加写档代码。要用版本配合嘅 LLVM 工具。长期开住嘅服务要趁容器仲喺度储存同取回记录，唔可以假设删容器一定有档。

**对照**　presentation/coverage.md · Rust 实跑步骤同数字。 · [doc.rust-lang.org](https://doc.rust-lang.org/rustc/instrument-coverage.html) · [go.dev](https://go.dev/doc/build-cover) · [clang.llvm.org](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html)

---

## 第 48 页　今日学咗啲咩？

**20:30–20:38**　直接讲，唔使按键　由人手试一次报名，讲返点样将成个过程写成测试。

今日学咗啲咩？谂返转头，头先咁多段示范，其实都係由我平时点样人手试开始。

**台上**　停一停，等大家谂返自己平时会点试，再揭去下一页。

## 第 49 页　平时人手点样试，pytest 就照样做

**20:38–21:25**　页内按 3 下　pytest 先代小林报名，再帮主办方查名单。就算助手超时再交表，一样要对得上原本个编号。

平时我扮小林交表，再扮主办方查名单。今次交畀 pytest 做。Floci 喺本机模拟 AWS，报名助手可以问本机嘅 Qwen，再用工具交表。最难人手试嗰步，写完名单先超时，就用 OpenResty 拖慢回复。助手再交一次，pytest 自己查返名单。得一笔，剩九个位，编号对得上。最后睇 coverage.py，漏咗试边几行，边个测试试过重交，一睇就知。

**台上**　先沿蓝色箭嘴讲小林点报名。第一下讲写入后超时。第二下由 pytest 沿绿线指去 DynamoDB，对笔数、空位同编号。第三下讲 coverage.py 点样帮我搵漏咗嘅情况。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat。 · tests/fixtures/proxy.py · OpenResty 同 Lua。 · tests/fixtures/lambdas.py · 每个测试用自己嘅 Lambda，带埋测试名。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html) · tests/test_tickets.py · 门口验飞同退飞，分别用独立名单。

## 第 50 页　AI 一日改五次，我仲使唔使人手试五次？

**21:25–22:00**　页内按 4 下　由用家点验收开始，接口照旧就重用测试。趁改完仲记得，睇覆盖率补返漏咗嘅情况。

一开头我话，AI 一日帮我改五次，我又要人手试五次？做 FDE 要一脚踢，我会将平时点验收写成测试。小林张飞入到场，再扫就唔放行。只要接口照旧，里面点改都可以再跑。点解我觉得追到一百巴仙咁抵？横掂都要试，同一轮就知漏咗重交。趁我仲记得点解咁写，即刻补就最悭时间。听日返到去，拣一件你次次都要人手试嘅事，写成你第一个端到端测试。多谢大家！

**台上**　第一下讲用家点验收，第二下讲改完照跑，第三下讲点解趁早补返最抵。最后一下留畀大家谂自己个例子，开五分钟答问。

**对照**　presentation/demo-output.md · book、gap、report、refactor。100% 只计 src 入面嘅 Python 语句同分支。 · [github.com](https://github.com/alex-au-922/agent-e2e-testing-with-pytest)
