# 用 AI 写代码，还是要测端到端

[PowerPoint](agent-e2e-guangzhou.pptx) · [台上提示](../PRESENTER.md) · [本机预演](demo-output.md)

全场 45 页，连现场示范预 25 分钟，另外留 5 分钟答问。每页时间由封面开始计。页内按键只计逐步显示嘅内容，翻页要再按一下。每段现场示范喺终端按一次 Enter。

## 第 01 页　用 AI 写代码，还是要测端到端

**00:00–00:13**　直接讲，唔使按键　AI 帮手写代码，点验收都仲係你话事。

大家好，我係 Alex。用 AI 写 code，可以快好多。改完之后，你平时点试？假设你帮人写咗个报名系统，开场之前突然收到个电话。

**台上**　讲到「电话」就翻页，唔使先介绍工具。

**对照**　AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

## 第 02 页　仲有十分钟就开场，明明有门票，点解入唔到？

**00:13–00:45**　页内按 1 下　做呢套系统嘅人，要答得出叫人再报一次会有咩后果。

我平时喺香港搞 Python 聚会。大家试吓当自己係呢个报名系统嘅驻场工程师，主办方想点样报名，由你跟到尾。仲有十分钟就开场，门口打嚟。「小林明明有张电子门票㗎，我搵极都搵唔到上面个编号喎。不如叫佢报多次？」如果佢一早报咗名，咁样会唔会用多咗个位㗎？

**台上**　相片係讲者本人。先讲明係假设，按一下先读主办方个问题。门票用嚟讲故事，程式实际交返报名编号。

**对照**　假设嘅客户现场。测试验报名、余位同编号，冇模拟现场闸机。 · demo.py · wrong、bug

---

## 第 03 页　点解要喺自己部机做端到端测试？覆盖率有 100% 就够？

**00:45–00:55**　直接讲，唔使按键　每次改完都想快啲试，又想知有冇漏。

如果次次改完都要由报名试到去对名单，点样先可以快啲？同埋，试到几时先算够？

**台上**　讲完两个问题就翻页。

## 第 04 页　个客问我「你哋成 team 有几多人㗎？」

**00:55–01:34**　页内按 3 下　做 FDE 要一脚踢，改得越快，留畀自己人手试嘅时间就越少。

如果你做 FDE，即係 Forward Deployed Engineer，去客户度由头跟到尾，人哋有时会问你，你哋成 team 有几多人㗎？我就会谂起四哥。写 code 嗰个、负责 deploy 嗰个、做 testing 嗰个，全部都係我……一个人。咁就大件事喇。AI 一日帮我改五次，唔通我又要人手试五次？我宁愿试第一次嗰阵，就将报名、查名单、对编号呢几步写低。以后喺自己部机行一次 pytest，就可以再试晒呢几步。

**台上**　畀大家望清楚原图。第一下划走电影字幕，读到「我」停半秒。第二下先讲「一个人」。第三下讲点解要自动试。

**对照**　《少林足球》（2001）谢贤饰演强雄。原图来自香港01，右边係今次分享改写嘅对白。 · [global.hk01.com](https://global.hk01.com/开罐/60371759/谢贤离世-网民难忘-少林足球-迷因-赞四哥型到89岁-有边个得) · 一日改五次係举例。第 31、34 页会用同一个测试对照改动前后。

## 第 05 页　点解我会将覆盖率目标定喺 100%？

**01:34–02:05**　页内按 2 下　由第一日开始就睇覆盖率，趁自己仲记得啱啱改咗乜，补返漏咗嘅情况。

覆盖率即係跑测试嗰阵，自己写嘅代码行过几多。做 FDE 要一脚踢，我会由第一日就将自己写嗰部分嘅覆盖率目标定喺一百巴仙。点解？横掂改完都要试，跑嗰阵顺手记低边啲代码冇行过，趁我仲记得点解要写嗰几行就补返。假设漏咗嗰 0.1% 啱啱就係小林重试嗰段，咁点算？好，连呢段都试埋，个编号就一定啱？

**台上**　先问台下九成九够唔够。第一下揭开 100% 个目标，第二下问收到嘅编号啱唔啱。

**对照**　pyproject.toml · tool.coverage.run · demo.py · report、wrong

---

## 第 06 页　点解要做黑箱测试？你平时会点试个报名系统？

**02:05–02:14**　直接讲，唔使按键　先由用家角度讲清楚，做到点先算报到名。

唔使睇代码住。假设我而家交个报名系统畀你，你会点试？

**台上**　停一停，等大家讲一两个步骤。

## 第 07 页　黑箱测试，就係照你平时咁试

**02:14–02:51**　页内按 2 下　用家会试嘅步骤，可以原封不动写成测试。

我会扮小林报一个位。收到门票，我再入主办方个后台，搵返个报名编号，顺手睇埋十个位係咪净返九个。试嗰阵我唔使知入面叫过边个函数，呢个就係黑箱测试。下面我畀 pytest 一份新名单，由十个位开始，照做头先嗰几步。由交表试到查名单，成条路一齐试，就係今次讲嘅端到端。

**台上**　先讲上面一行。第一下畀大家对照下面每一步，第二下对空位同编号。今次经报名接口交表，冇模拟手机画面同门口部机。

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat · tests/fixtures/dynamodb.py · seats、bookings_table

## 第 08 页　小林叫 AI 帮佢报名，去到边一步先扣位？

**02:51–03:36**　页内按 3 下　搞清楚边个决定用工具，边个真係改到份名单。

小林话「我确认报名，帮我留一个位。」中间个机械人就係报名助手，用 Strands 写嘅，放喺 Lambda 入面跑。佢经 Bedrock 问模型下一步做咩。模型话用报名工具。讲到呢度，仲有十个位㗎。要等助手真係用咗个工具，喺 DynamoDB 登记同扣位，先至剩返九个。最后小林收到个报名编号，门口就靠呢个编号对名单。

**台上**　第一下停喺模型，问仲有几个位。第二下指住工具同 DynamoDB。第三下对小林收到嘅编号。呢份表只报一个位。

**对照**　src/handler.py · handle · src/agent.py · BookingAgent.run、BookingAgent.reserve · src/booking.py · BookingStore.reserve

---

## 第 09 页　唔连 AWS，点试成个报名流程？用 Floci 喺自己部机试

**03:36–03:45**　直接讲，唔使按键　想成条路一齐试，要有程式可以用嘅模型同名单。

下下都要将程式摆上 AWS 先试得？我想喺自己部机改完就试，所以用 Floci。

**台上**　翻页对返头先嗰三个 AWS 服务。

## 第 10 页　Floci 点样喺你部机模拟 AWS？

**03:45–04:26**　页内按 2 下　喺本机照用 AWS 接口，pytest 可以自己去查结果。

Floci 喺我部机模拟三个 AWS 接口。左边，pytest 扮小林，经 Lambda 嘅 Invoke 接口交表，Floci 就用 Docker 开个容器，跑返报名助手。上面，助手经 Bedrock 问模型。我部机用 llama.cpp 跑紧 Qwen3 1.7B，今次就係由佢答。下面，报名工具将资料写入 DynamoDB。留意绿色条线，pytest 唔使再问助手，自己去查名单。

**台上**　先由左边讲到 Lambda，按一下睇上面同下面嘅请求。第二下由 pytest 直接去张表。Floci 模拟接口，模型另外喺本机跑。

**对照**　src/handler.py · handle · tests/fixtures/lambdas.py · booking_functions · tests/test_booking.py · lambda_client.invoke、dynamodb_client.scan · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · Qwen 图标 © 2023 LobeHub，MIT 许可见 presentation/NOTICE.md

## 第 11 页　点样将头先嗰几步写成 pytest 测试？

**04:26–05:23**　页内按 3 下　报名、查名单、对编号，每一步都搵得返对应嘅代码。

睇第一个红框，invoke 就係交表。跟住 scan 直接读返份名单。点解有两行嘅？一行记低净返几个位，另一行先係小林嗰次报名。最后嗰几行 assert，就係我哋要求佢做啱嘅嘢。要剩九个位，得一笔报名，仲要对得返小林收到嘅编号。依家一齐试吓，唔使读晒成串字，睇两行开头同结尾係咪一样。程式会帮我哋逐个字对晒。

**台上**　按三下，逐步指出交表、查表、核对。切去终端跑 book。指住「小林收到嘅编号」同「名单记低嘅编号」，再指住剩返几个位。

现场第 1 段，按 Enter　`uv run --locked demo.py book`　[睇输出](demo-output.md#book)

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat。节录接口同断言，略去输入、解码、读数同打印。 · presentation/demo-output.md · book

---

## 第 12 页　Floci、OpenResty 同 coverage.py 各自帮我哋试啲咩？

**05:23–05:33**　直接讲，唔使按键　本机试到报名，再试收唔到回复同搵出漏咗边段冇试嘅代码。

正常报名试到喇。点样可以次次都试到断线？仲有，头先个测试行过边几行代码？

**台上**　讲完就翻页，将问题对返三样工具。

## 第 13 页　想喺自己部机试晒呢几样嘢，要用咩工具？

**05:33–06:12**　页内按 2 下　Floci 畀程式用 AWS 接口，OpenResty 拖慢回复，coverage.py 记低边个测试行过边行。

想喺自己部机报名，改个地址，叫程式连去 Floci。想试已经扣咗位，但助手收唔到回复，我就用 OpenResty，喺中间加几行 Lua，叫佢迟几秒先覆。想知畀返原本个编号嗰行有冇试过，就开 coverage.py 份报告，撳一下，睇返係边个测试。先睇吓 pytest 点开齐啲服务。

**台上**　由上至下讲。每次按一下先讲下一行。后面先讲点写 Lua。

**对照**　tests/fixtures/floci.py · tests/fixtures/proxy.py · tests/fixtures/lambdas.py · pyproject.toml · tool.coverage.run

## 第 14 页　跑 14 个测试，要开 14 次 Floci？

**06:12–06:49**　页内按 3 下　开得耐嘅服务可以共用，每个测试就用自己份名单。

开一次模型要等一阵。我用 pytest 嘅 session fixture，成轮测试开一次就够。大家睇中间，Floci 收到问模型嘅请求，就交畀 llama.cpp。咁上一个测试扣咗个位，会唔会搞到下一个少咗个位？唔会，每个测试都有张新表。试满额我就畀佢零个位，试抢最后一个位就畀佢一个。

**台上**　三下分别睇开服务、转交模型同收尾。正常报名共用 Floci，另有一个只回文字嘅 Floci 做对照。session fixture 负责开同关。

**对照**　tests/fixtures/floci.py · floci_container，节录网络同模型地址。镜像略去 SHA256 摘要，省略代理开关同健康检查。 · tests/fixtures/bedrock.py · model_container、model_internal_url · tests/fixtures/dynamodb.py · seats、bookings_table · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md)

## 第 15 页　同一个 Floci，点解有两个地址？

**06:49–07:21**　页内按 2 下　电脑同容器用嘅地址唔同，连到嘅係同一份名单。

企喺我部电脑呢边，pytest 要用 Docker 分配畀佢个 port。去到 Lambda 个容器入面，如果我又写 localhost，就会搵返自己。喺同一个 Docker 网络入面，直接用 Floci 个容器名同 4566 就搵到佢。地址唔同，去到嘅地方一样，所以入面写完，出面查得到。

**台上**　第一下指住 pytest 用嘅地址，第二下指住容器入面用嘅地址。用头先两个一样嘅报名编号做例子。

**对照**　tests/fixtures/floci.py · floci_endpoint、floci_internal_url。两个地址分行显示，端口由 get_exposed_port(4566) 取得。 · tests/fixtures/lambdas.py · booking_functions

## 第 16 页　Lambda 点知要连 Floci？

**07:21–08:04**　页内按 3 下　测试开 Lambda 嗰阵先畀佢本机地址，报名程式唔使改。

如果程式写死咗去 Floci，上到 AWS 咪要再改？我将设置留到开 Lambda 嗰阵先畀。第一组係表名同模型名，报名程式用 pydantic-settings 读。第二组係地址，AWS SDK 就识得将请求送去 Floci。最后叫佢经 OpenResty，同埋只试一次。咁一阵见到交咗两次表，就知道係助手再试，唔係 SDK 偷偷帮佢交多次。

**台上**　依次指出应用设置、服务地址、代理同尝试次数。展示嘅係 pytest 开测试用 Lambda 嘅设置，台下唔使手动打环境变量。

**对照**　tests/fixtures/lambdas.py · booking_functions。环境节录，另有 Bedrock 单独地址同测试名。 · src/settings.py · src/handler.py · src/models.py · BookingRequest、BookingResult · [docs.aws.amazon.com](https://docs.aws.amazon.com/sdkref/latest/guide/feature-ss-endpoints.html)

## 第 17 页　模型话「用报名工具」，小林就报咗名？

**08:04–08:52**　页内按 1 下　模型可以要求用工具，净係问模型唔会帮人登记。

头先係成个报名助手帮小林报名。今次我拆开嚟，净係问 Qwen。第一句「我确认报名，帮我留一个位。」佢话要用 reserve，即係报名工具。第二句「我净係问吓，唔报名。」佢就用文字答。咁第一句小林报咗名未？我冇畀任何程式执行个工具，查返张表，十个位仲喺晒度。模型识拣工具，同件事真係做咗，係两回事。

**台上**　跑 model，先指出 toolUse 同文字回复，再按一下揭开名单结果。时间许可先用 words，另一个 Floci 只回固定文字，助手攞唔到报名编号。

现场第 2 段，按 Enter　`uv run --locked demo.py model`　[睇输出](demo-output.md#model)

答问用　`uv run --locked demo.py words`　[睇文字对照](demo-output.md#words)

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_stub.py · test_text_only_reply_cannot_complete_booking · src/agent.py · BookingAgent.run、reserve · tests/fixtures/bedrock.py · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · [github.com](https://github.com/ggml-org/llama.cpp) · [strandsagents.com](https://strandsagents.com/docs/user-guide/concepts/tools/python-tools/)

## 第 18 页　报完名，点解 Lambda 个容器仲未停？

**08:52–09:27**　页内按 2 下　要睇报名程式行过边几行，就要喺运行佢嘅容器入面记。

如果我净係喺电脑开 coverage.py，睇到嘅係 pytest 点交表。真正帮小林报名嗰段程式，喺另一个地方跑㗎。睇中间，Lambda 个 Python 程式收到张表，交畀 handle，做完就交返结果。咦，佢又返去等下一份表，仲未停喎。咁我几时先可以攞到份记录？

**台上**　第一下跟住份表去 handle。第二下睇最后嗰支箭嘴。讲清楚完成一次报名同停低个程式係两件事。

**对照**　tests/test_booking.py · lambda_client.invoke · tests/fixtures/lambdas.py · lambda_image、booking_functions · src/handler.py · handle · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/lambda.md)

## 第 19 页　点样睇到 Lambda 入面行过边几行代码？

**09:27–10:00**　页内按 4 下　喺 Lambda 测试镜像嘅启动指令加上 coverage.py。

我只改测试嗰个 Docker 镜像点开。由左边读落去，先开 coverage.py，跟住先开 awslambdaric，负责等人交表。有人交表，佢就会搵下面指定嘅 handle 帮人报名。中间嗰个 USR1 我留返一阵讲，佢同攞返份记录有关。报名程式本身一行都唔使加。

**台上**　四下依次睇 coverage run、储存信号、等请求嘅程式同 handle。上面係镜像点启动，下面係开 Lambda 时拣边个入口。

**对照**　tests/fixtures/lambdas.py · lambda_image 入面嘅 Dockerfile。长指令分行展示，略去镜像摘要同安装依赖。 · tests/fixtures/lambdas.py · booking_functions 用 ImageConfig 指定 src.handler.handle。 · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)

## 第 20 页　删容器之前，点样攞返覆盖率记录？

**10:00–10:36**　页内按 3 下　容器仲运行紧，都可以先储低记录再删。

一份表做完，个程式仲等紧下一份。测试就快收工，如果呢个时候删咗个容器，里面未攞返嚟嘅记录就冇喇。所以 pytest 先经 Docker 发个叫 SIGUSR1 嘅信号。头先个设置就係话，收到信号，储低份记录，个程式继续跑。等佢写完，我就将份记录复制返电脑，最后先删。

**台上**　指住右边部电脑，跟住信号去左边，再跟份记录返嚟。留意删容器排最后，测试失败都要收返记录。

**对照**　tests/fixtures/lambdas.py · lambda_image、_collect_coverage、booking_functions · pyproject.toml · parallel = true · mise.toml · test · demo.py · coverage combine

## 第 21 页　点知边个测试用过呢个 Lambda？

**10:36–11:06**　页内按 2 下　将测试名跟埋入 Lambda，记录就有名可以对。

如果只係攞返一堆档案，我点知边份係边个测试？pytest 一早就知道自己跑紧边个测试。由 request.node.name 攞到个名，连埋今次用嘅参数。开 Lambda 嗰阵，将佢放入 COVERAGE_CONTEXT。要开两个 Lambda，就两个都畀同一个名。

**台上**　第一下指住测试名点嚟，第二下指住开 Lambda 嗰阵填落边度。呢个设置由 fixture 负责，跑测试嗰个人唔使填。

**对照**　tests/fixtures/lambdas.py · test_function_name、booking_functions。节录创建时传入嘅测试名。 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 22 页　打开覆盖率报告，去边度睇测试名？

**11:06–11:29**　页内按 3 下　报告入面每一行都可以查返边个测试行过。

呢度只计 src 入面我哋写嘅 Python 代码，连埋分支一齐计。coverage.py 会记低边个测试行过边行。合并完啲记录，打开 HTML 报告，撳嗰行隔篱嘅数字，就见到测试名。

**台上**　三下分别指住范围、测试名同网页显示设置。下一页跟住同一个名行一次。

**对照**　pyproject.toml · tool.coverage.run、tool.coverage.html · tests/fixtures/lambdas.py · 容器用 COVERAGE_FILE 指定 /tmp/coverage/.coverage，复制返本机先合并。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 23 页　一个测试用两个 Lambda，份报告点计？

**11:29–11:57**　页内按 3 下　换咗个 Lambda 继续试，份报告照样认得係同一个测试。

假设小林报咗名，但收唔到回复。我特登唔睇第一个 Lambda 嘅回复，换第二个 Lambda 再交同一份表。两个容器各自记一份，个测试名一样。合并之后，你喺报告见到嘅就係一个测试名。

**台上**　由左至右跟住个测试名。今次第一次有回复，pytest 特登唔睇。下一节先至真係拖慢个回复。

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · tests/fixtures/lambdas.py · test_function_name、booking_functions · src/booking.py · BookingStore.reserve · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 24 页　11 个测试都通过，点解仲有一行红色？

**11:57–12:29**　页内按 2 下　11 个测试全部通过，都可以漏咗攞返原编号呢一步。

十四个测试，我特登唔跑嗰三个会重复交表嘅。剩低十一个全部通过，覆盖率有 98.17%。差少少啫，差喺边呢？睇上面条红色，第 47 行，攞返原本个编号嗰行，一次都冇行过。下面我净係试换个 Lambda 再交表。你见到 1 ctx，撳开就知係边个测试行过。

**台上**　先睇 98.17% 下面条红色。再睇第二轮，撳开 1 ctx。记住头先冇跑嗰三个测试，最后派错编号嗰阵会再见。

预演或答问用　`uv run --locked demo.py gap`　[睇输出](demo-output.md#gap)

**对照**　demo.py · gap、restart · output/htmlcov/gap 同 output/htmlcov/restart · src/booking.py 第 47 行。全套报告显示 3 个 context。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 25 页　换个 Lambda 再交表，个报名编号会唔会变？

**12:29–13:13**　页内按 1 下　第二个 Lambda 冇上次嘅记忆，都要攞得返原本个报名编号。

睇左边，两个容器编号唔同，肯定换过个 Lambda。第一次睇到小林已经喺名单，我记低个报名编号，唔睇助手覆咗咩。跟住交返同一份表。睇右边，今次收到个编号，同头先喺名单抄低嗰个一样。查多次，得一笔，仲有九个位。就算个助手换咗，登记嗰份资料仲喺度。

**台上**　切去终端跑 restart。先对左边两个短编号，再对右边两个长编号，最后按一下。下一步试吓助手自己等唔到回复会点。

现场第 3 段，按 Enter　`uv run --locked demo.py restart`　[睇输出](demo-output.md#restart)

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · presentation/demo-output.md · restart · output/htmlcov/restart · src/booking.py 第 47 行

---

## 第 26 页　小林等唔到回复，到底报咗名未？用 OpenResty 试两种超时

**13:13–13:23**　直接讲，唔使按键　同样係等唔到回复，可能报咗名，亦可能未报。

头先我自己唔睇个回复。今次试真啲，如果报名助手真係等极都等唔到，佢点算？

**台上**　请大家估下，冇回复可唔可以当报名失败。

## 第 27 页　助手等唔到回复，点知扣咗位未？

**13:23–13:51**　页内按 1 下　等唔到回复嗰阵，助手未必知名单改咗未。

如果主办方话满额，件事好清楚，冇位喇。不过，假如助手等唔到回复，可能份表未去到，亦可能登记好晒，净係个回复迟咗。助手再交一次，第一种要帮小林留位，第二种就唔可以扣多个位。两次都冇回复，助手就要停，唔可以话报咗名。

**台上**　指上面两处超时位置，再按一下睇中间两行。主办方张名单可以分辨两种结果。

**对照**　tests/test_booking.py · test_sold_out_booking_leaves_no_record_or_receipt · tests/test_recovery.py · test_retry_reserves_one_seat、test_two_timeouts_stop_without_a_receipt

## 第 28 页　点样每次都试到「扣咗位，收唔到回复」？

**13:51–14:22**　页内按 2 下　用 OpenResty 控制慢喺边一步，唔使等网络真係出事。

人手试，你可以试足一日都撞唔到登记完先至超时。我喺报名工具同 DynamoDB 中间放个代理，叫 OpenResty。佢可以行 Lua 呢种程式语言。用几行 Lua，就拣到係份表迟啲交，定係登记完先拖慢个回复。下面条线就畀 pytest 直接查名单，唔经呢个代理。

**台上**　第一下指住 pytest 直接查表，第二下指住两种情况嘅参数。同一个测试，用两种情况各跑一次。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat · tests/fixtures/proxy.py · fault_proxy_image、fault_lua、fault_proxy_container · [openresty.org](https://openresty.org/en/)

## 第 29 页　点样指定今次喺边一步超时？

**14:22–14:58**　页内按 3 下　每个测试写自己嗰份 Lua，做完唔会影响下一次。

例如我今次想试登记完先超时，pytest 就将呢个选择写入 fault.lua。写好，重开今次测试用嘅 OpenResty，等佢话准备好，先交表。下面嗰句係话，每次有请求入嚟，先行呢份 Lua，睇吓係咪今次要拖慢嗰个。下个测试有自己份档案，唔会用错上次嗰份。

**台上**　三下依次指出写入、重开代理同读入 Lua。health 回 200 代表代理准备好，唔代表小林报咗名。

**对照**　tests/test_recovery.py · fault_lua.write_text、restart 同 HttpWaitStrategy。节录，下一页展开 Lua。 · tests/fixtures/proxy.py · fault_proxy_image 嘅 nginx.conf、fault_lua 同 fault_proxy_container

## 第 30 页　情况一　超时嗰阵，小林仲未上名单

**14:58–15:34**　页内按 3 下　第一次冇交到份表，第二次先至真係扣位。

报名工具只肯等两秒。第一次交表畀 OpenResty 拦住，等足四秒，最后都冇交去 Floci。两秒一到，报名工具已经话等唔切。嗰阵十个位仲喺度。助手再交，OpenResty 认得第一次拦过喇，今次就放行。小林呢个时候先至报到名，十个位变九个。

**台上**　先指住只拦第一次嘅条件。再指住等四秒同 504。最后指住第二次点解可以成功。两次请求可能有一段时间重叠。

预演或答问用　`uv run --locked demo.py timeouts`　[睇输出](demo-output.md#timeouts)

**对照**　tests/test_recovery.py · timeout-before-commit。节录 Lua，略去读取请求头、日志同成功后延迟嘅处理。 · src/handler.py · read_timeout=2 · tests/fixtures/lambdas.py · AWS_MAX_ATTEMPTS = 1

## 第 31 页　情况二　超时嗰阵，已经扣咗一个位

**15:34–16:21**　页内按 3 下　第一次登记成功但回复迟咗，再交表有机会扣多一个位。

今次我调转做，畀第一份表去到 Floci。收到 200，已经登记咗，十个位变咗九个。OpenResty 扣住个回复，等四秒先覆，报名工具只等两秒，所以助手又交多次。依家试一个我特登改错嘅版本。小林撳一次，估吓仲有几个位？睇终端，应该係九，点解得返八嘅？

**台上**　切去终端跑 bug。指住第一次已经写入同四秒延迟，见到 assert 8 == 9 先按最后一下。今次预期测试失败。

现场第 4 段，按 Enter　`uv run --locked demo.py bug`　[睇输出](demo-output.md#bug)

**对照**　tests/test_recovery.py · 节录写入后超时一段，略去记录首次写入编号嘅日志。 · demo.py · bug 喺副本将 self.confirmation_id 换成 call_id。 · presentation/demo-output.md · bug

---

## 第 32 页　助手再交一次，点样先可以帮小林留位，又唔会扣两次？

**16:21–16:31**　直接讲，唔使按键　要分清楚係同一份申请再交，定有人新报名。

小林明明净係撳过一次。个助手帮佢交咗两次，系统凭咩认得返係同一份表？

**台上**　请台下估吓，应该用边个编号认返份表。

## 第 33 页　小林只报咗一次名，点解扣咗两个位？

**16:31–17:17**　页内按 2 下　分得清工具执行咗几次，同小林报咗几次名。

小林只撳过一次确认，份表有个确认号。助手第一次交表，十个位变九个。等唔到回复，助手再叫多次工具。睇上面，call_id 係今次用工具嘅编号，每次都会变。我用咗佢去认份表，系统就以为有两份表，扣到剩八个。下面我改用份表嘅 confirmation_id。同一份表再交，确认号冇变，系统就知报咗名，畀返原本个报名编号小林。确认号用嚟认返份表，报名编号先係小林入场用嗰个。

**台上**　第一下睇上面个红框，第二下对住同一行睇下面。两个版本都叫咗两次工具。下页用返头先个测试，睇下仲会唔会扣多次。

**对照**　src/agent.py · BookingAgent.reserve。上面係 demo.py 嘅 bug 版本，下面係原本嗰行。 · src/booking.py · BookingStore.reserve · tests/test_recovery.py · test_retry_reserves_one_seat。比较两次工具编号、名单同报名编号。

## 第 34 页　改完再试，仲会唔会扣多一个位？

**17:17–18:00**　页内按 1 下　同一个测试再跑一次，对返报名编号同剩低嘅位。

我冇改测试，照旧等第一次登记完先拖慢个回复。你睇，助手用咗两次工具，但係名单得一笔，仲有九个位。再对埋上面两行，第一次登记嗰个编号，同助手第二次交表之后收到嗰个，完全一样。呢个先係小林可以用嘅报名编号。

**台上**　跑 fix。先对照上次嘅 8 同今次嘅 9，再指住两行一样嘅编号。按一下揭结果。计时用今次终端显示嘅数字。

现场第 5 段，按 Enter　`uv run --locked demo.py fix`　[睇输出](demo-output.md#fix)

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat[timeout-after-commit] · presentation/demo-output.md · bug、fix

## 第 35 页　14 个测试全部通过，100% 计咗啲咩？

**18:00–18:30**　页内按 1 下　睇清楚报告入面 100% 个分母。

我跑返齐十四个测试。十三个经 Lambda，一个净係问模型。今次计嘅係 src 入面一百零一句可以执行嘅 Python 代码，同埋八个分支结果，全部行过。个模型听唔听得明第二种讲法呢？睇呢个百分比你答唔到，要换另一句再试。

**台上**　指左边两个分母同右边 TOTAL，最后按一下。用预演嘅 report，唔使喺台上等佢跑。

预演或答问用　`uv run --locked demo.py report`　[睇输出](demo-output.md#report)

**对照**　pyproject.toml · source = ["src"] · demo.py · report · output/htmlcov/report/index.html · 14 个测试，其中 13 个用 Lambda

---

## 第 36 页　代码覆盖率有 100%，你敢唔敢交畀客户用？

**18:30–18:40**　直接讲，唔使按键　就算每行都行过，都要答返客户最关心嘅问题。

假设啱啱个报告係你嘅，个客问你，听朝开畀人报名，得未？你仲想试啲咩？

**台上**　等台下举一个例子。

## 第 37 页　客户问「听日几千人一齐报名，顶唔顶得顺？」

**18:40–19:16**　页内按 1 下　分开本机已经试到嘅事，同上线前要另外试嘅事。

我可以话畀个客知，今次呢句广东话，呢个模型识拣啱工具。同一份表交多次，测试入面亦都只扣一个位。不过听朝几千人一齐入嚟，要等几耐，成本几多，我未试过。正式模型要试返客户平时啲讲法。去到 AWS，仲要用实际权限，试清楚边个改到份名单，断线又会点。

**台上**　先讲表格两行，再按一下拎出延迟、成本同权限。讲返开场，小林嗰个问题其实喺自己部机就可以捉到。

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_recovery.py · test_retry_reserves_one_seat · 今次只用本机模型同本机 AWS 接口，冇做正式环境测试。

## 第 38 页　小林明明报咗名，点解仲入唔到场？

**19:16–20:54**　页内按 2 下　净係数人数同空位，睇唔出小林收到嘅编号啱唔啱。

返去开场嗰个电话。个客话，小林喺门口，有张飞都入唔到场。究竟边度出咗事？我特登改错咗一行，睇吓头先嗰啲测试捉唔捉到。第一次登记成功，回复未返到，助手又交咗一次。名单得一个小林，仲有九个位。有冇问题？如果我做完净係数一数，就会以为可以交货。睇吓门口份名单，编号係 3a 开头。小林手机嗰个呢？52 开头。名单冇呢个编号，门口点会验到？原来助手第二次交表嗰阵，程式畀咗个新编号佢，冇攞返原本嗰个。唔使叫小林报多次，核对返资料，搵返登记嗰个编号就得。咁边一行测试捉到呢个错？

**台上**　一到呢页就按 Enter 跑 wrong。等紧嗰阵重温正常版报告第 47 行嘅 3 ctx。第一下对比两个编号，第二下讲点解验唔到飞。投影片用预演编号头 8 个字，现场只对同一轮嘅两串编号。

现场第 6 段，按 Enter　`uv run --locked demo.py wrong`　[睇输出](demo-output.md#wrong)

**对照**　demo.py · wrong。喺临时副本将 return original_id 改成 return booking_id。 · presentation/demo-output.md · wrong。登记后超时嗰次预演嘅两个编号。 · tests/test_recovery.py · test_retry_reserves_one_seat。门票代表回传嘅报名编号。

## 第 39 页　覆盖率有 100%，pytest 点解仲会报错？

**20:54–21:30**　页内按 3 下　coverage.py 睇边行执行过，pytest 帮你对返个结果係咪用户想要嘅。

报告话派编号嗰行行过，佢冇话个编号啱。第一句问仲有冇九个位，有，所以过。第二句问，名单上唯一嗰个编号，同小林收到嗰个一唔一样？唔一样，呢度就捉到喇。十四个测试入面，有三个都捉到同一个错。记唔记得头先 98.17% 嗰阵漏咗边段？就係再交同一份表嗰段。追到一百巴仙令我发现有嘢未试，至于试完啱唔啱，就要靠呢两句。

**台上**　第一下先睇空位，第二下框出对编号嗰句，第三下睇整套结果。画面係登记后超时嗰条测试，只略去失败时嘅提示字句。另外两条分别係换个 Lambda 同同时重交。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat[timeout-after-commit]。节录两句断言。 · presentation/demo-output.md · gap、wrong。 · demo.py · wrong 同时保留 pytest 退出码同覆盖率报告。

## 第 40 页　改咗函数名，点解 14 个测试都唔使改？

**21:30–22:02**　页内按 1 下　写测试嗰阵，拣用户睇得到嘅结果。改内部做法可以照用返同一套测试。

第一版，我将 BookingStore 入面嘅 reserve 改名做 reserve_seat。助手畀模型用嘅工具仲係叫 reserve。小林照旧报到名，门口验到飞，十四个测试一行都唔使改。第二版就係头先嗰个，程式派错编号。呢次要改返个程式，唔好改个测试去就佢。有人可能会问，我平时都唔係写 Python，咁呢套嘢关唔关我事？

**台上**　第一行係 refactor 嘅预演，第二行係头先 wrong 嘅实跑结果。两次都跑晒原本嗰 14 个测试。唔使现场再等一轮。

预演或答问用　`uv run --locked demo.py refactor`　[睇输出](demo-output.md#refactor)

**对照**　demo.py · refactor 同 wrong 都只改临时副本入面嘅 src。 · presentation/demo-output.md · refactor、wrong。

## 第 41 页　我平时唔係写 Python，今日学嗰套用唔用得着？

**22:02–22:40**　页内按 1 下　写测试同写后端可以用唔同语言。要睇后端行过边段代码，就喺后端开覆盖率。

用得。门口个职员对编号嗰阵，边会理个系统用咩语言写？我写测试嗰阵，一样可以由外面睇。只要两个接口同资料格式冇变，测试点交表、点查、预期见到乜都可以保留。打包同开服务嗰部分就跟住后端改。pytest 喺外面试，想知里面行过边段代码，就要用返嗰种语言嘅工具。Go 同 Rust 编译嗰阵开，Node.js 同 Java 可以启动嗰阵开。我用同一条 pytest 测试，分别试过呢四种语言嘅小程序，第一次报名同重交都试过。有人会问，咁编译完剩返一个执行档，又点睇到行过边几行呢？

**台上**　今日成套 Lambda 示范用 Python。下面四种语言分别用细程式验证过点样出记录。Go 要喺执行时指定 GOCOVERDIR，Node.js 要指定目录。想逐个测试追返去，要另外分开记录。

**对照**　presentation/coverage.md · 四种语言嘅记录点攞。 · [go.dev](https://go.dev/doc/build-cover) · [nodejs.org](https://nodejs.org/api/cli.html#node_v8_coveragedir) · [www.jacoco.org](https://www.jacoco.org/jacoco/trunk/doc/agent.html) · [doc.rust-lang.org](https://doc.rust-lang.org/rustc/instrument-coverage.html)

## 第 42 页　譬如我写 Rust，编译完仲点睇覆盖率？

**22:40–23:25**　页内按 2 下　编译时加记录功能。用同一个执行档试两个情况，合并记录就知漏咗边行。

拣 Rust 做个例子，因为佢同 Go 一样，编译完可以直接跑个执行档。试嘅仲係头先嗰条规则，第一次畀个新编号，再交就用返原本嗰个。呢个 Rust 程序得十行，编译嗰阵开覆盖率。编译完未有成绩住。直接跑个执行档，正常结束就会有一份记录。头一转我净係试第一次报名，十行行咗八行。咦，畀返原本个编号嗰行，一次都冇行过喎。咁我唔使再编译，用返同一个执行档试多次，今次交返原本个编号。合埋两份记录，十行都行过晒。呢度数行数，头先 Python 连分支都计埋，个百分比唔好直接比较。最抵係我冇写第二套测试，试完个结果，顺便就知原来漏咗再交嗰段。返到我哋个报名系统，又点样串埋一齐呢？

**台上**　第一下加埋重交同合并结果，第二下睇记录点处理。冇跑 cargo test，亦冇喺程序加写档代码。要用版本配合嘅 LLVM 工具。长期开住嘅服务要趁容器仲喺度储存同取回记录，唔可以假设删容器一定有档。

**对照**　presentation/coverage.md · Rust 实跑步骤同数字。 · [doc.rust-lang.org](https://doc.rust-lang.org/rustc/instrument-coverage.html) · [go.dev](https://go.dev/doc/build-cover) · [clang.llvm.org](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html)

---

## 第 43 页　今日学咗啲咩？

**23:25–23:33**　直接讲，唔使按键　由人手试一次报名，讲返点样将成个过程写成测试。

今日学咗啲咩？谂返转头，头先咁多段示范，其实都係由我平时点样人手试开始。

**台上**　停一停，等大家谂返自己平时会点试，再揭去下一页。

## 第 44 页　平时人手点样试，pytest 就照样做

**23:33–24:23**　页内按 3 下　pytest 先代小林报名，再帮主办方查名单。就算助手超时再交表，一样要对得上原本个编号。

平时我会点试？先扮小林交表，再扮主办方查名单。依家呢两步都交畀 pytest。Floci 喺我部机模拟 Lambda、Bedrock 同 DynamoDB，Strands 经 Bedrock 接口问本机嘅 Qwen。最难试係名单已经有小林个名，但助手收唔到回复。我用 OpenResty 喺写入之后拖慢回复，等助手再交同一份表。跟住 pytest 直接查名单。得一笔报名，仲有九个位。最紧要係小林张飞嘅编号同名单一样，到门口先对得上。最后睇 coverage.py，就知边个测试行过重交嗰几行。咁点解我仲会追到一百巴仙？

**台上**　先沿蓝色箭嘴讲小林点报名。第一下讲写入后超时。第二下由 pytest 沿绿线指去 DynamoDB，对笔数、空位同编号。第三下讲 coverage.py 点样帮我搵漏咗嘅情况。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat。 · tests/fixtures/proxy.py · OpenResty 同 Lua。 · tests/fixtures/lambdas.py · 每个测试用自己嘅 Lambda，带埋测试名。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 45 页　点解我觉得 100% 覆盖率咁抵做？

**24:23–25:00**　页内按 3 下　测试写一次，每次改完都用得返。覆盖率帮我搵漏咗边度，用户点验收就决定要对啲乜。

如果要我拣一样写代码嗰阵最抵做嘅嘢，我会由第一日就将自己写嗰部分嘅覆盖率目标定喺一百巴仙。自己写嗰部分有一百零一条语句同八个分支结果，合共一百零九。第一次试到一百零七个，除返就係九十八点一七巴仙。由九十八点一七追落去，我先发现，原来小林收唔到回复再交表，嗰段冇试过。补个测试要时间，但趁我仲记得啱啱改咗乜就最容易。到一百巴仙，我都仲要对一对小林张飞同名单个编号。AI 帮我改几多次，呢套测试都可以再用。下次你改完，第一样会人手试嘅嘢，就由嗰度开始写。多谢大家！

**台上**　第一下讲漏咗咩，第二下讲派错编号，最后留低听日就试得嘅做法，开五分钟答问。

**对照**　presentation/demo-output.md · gap、report、wrong。98.17% 同 100% 都係 Python src 嘅语句同分支合计。 · [github.com](https://github.com/alex-au-922/agent-e2e-testing-with-pytest)
