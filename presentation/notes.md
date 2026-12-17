# 用 AI 写代码，还是要测端到端

[PowerPoint](agent-e2e-guangzhou.pptx) · [台上提示](../PRESENTER.md) · [本机预演](demo-output.md)

全场 48 页，连现场示范预 25 分钟，另外留 5 分钟答问。每页时间由封面开始计。页内按键只计逐步显示嘅内容，翻页要再按一下。每段现场示范喺终端按一次 Enter。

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

**对照**　《少林足球》（2001）谢贤饰演强雄。原图来自香港01，右边係今次分享改写嘅对白。 · [global.hk01.com](https://global.hk01.com/开罐/60371759/谢贤离世-网民难忘-少林足球-迷因-赞四哥型到89岁-有边个得) · 一日改五次係举例。第 31、34 页会用同一个测试对照改动前后。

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

**03:23–04:01**　页内按 3 下　Floci 喺本机提供三个 AWS 接口。Qwen 建议用工具，报名程式负责写入名单。

Floci 喺我部机模拟三个 AWS 接口。左边，pytest 扮小林，经 Lambda 嘅 Invoke 接口交表，Floci 就用 Docker 开个容器，跑返报名助手。上面，助手经 Bedrock 问模型。我部机用 llama.cpp 跑紧 Qwen3 1.7B，今次就係由佢答。下面，报名程式将资料写入 DynamoDB。留意绿色条线，pytest 唔使再问助手，自己去查名单。

**台上**　先由左边讲到 Lambda。第一下指上面条路，Qwen 提议点做。第二下指下面，报名程式先会写入名单。第三下指绿色条线，由 pytest 查返实际结果。

**对照**　src/handler.py · handle · tests/fixtures/lambdas.py · booking_functions · tests/test_booking.py · lambda_client.invoke、dynamodb_client.scan · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · Qwen 图标 © 2023 LobeHub，MIT 许可见 presentation/NOTICE.md

## 第 11 页　交一次表，pytest 点样验收？

**04:01–04:55**　页内按 3 下　张表用一行记空位，另一行记小林嘅报名。所以得一笔报名，读张表就会见到两行。

人手点试，pytest 就照做。第一步，invoke 代小林交表，拎到个报名编号。第二步，scan 由主办方嗰边直接读张表。第三步，你估吓点解一个人报名，张表有两行？开头已经有一行记住仲有几个空位，小林报咗名先加一行。所以要查到两行、剩九个位，再对埋张飞上面个编号。试一次畀大家睇。睇住两串编号，程式会帮我哋逐个字对。

**台上**　按三下，依次指住交表、查表、核对。最后一个框先讲点解得一笔报名但有两行。切去终端跑 book，对两行编号同空位。

现场第 1 段，按 Enter　`uv run --locked demo.py book`　[睇输出](demo-output.md#book)

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat。节录交表、读表同核对结果，略去准备、解码同拆出空位及编号嘅代码。 · presentation/demo-output.md · book

---

## 第 12 页　Floci、OpenResty 同 coverage.py 各自帮我哋试啲咩？

**04:55–05:03**　直接讲，唔使按键　本机试到报名，再试收唔到回复同搵出漏咗边段冇试嘅代码。

正常报名试到喇。点样可以次次都试到断线？仲有，头先个测试行过边几行代码？

**台上**　讲完就翻页，将问题对返三样工具。

## 第 13 页　喺本机试报名助手，要用边三样工具？

**05:03–05:40**　页内按 2 下　Floci 畀程式用 AWS 接口，OpenResty 拖慢回复，coverage.py 记低边个测试行过边行。

想喺自己部机报名，改个地址，叫程式连去 Floci。想试已经扣咗位，但助手收唔到回复，我就用 OpenResty，喺中间加几行 Lua，叫佢迟几秒先覆。想知畀返原本个编号嗰行有冇试过，就开 coverage.py 份报告，撳一下，睇返係边个测试。先睇吓 pytest 点开齐啲服务。

**台上**　由上至下讲。每次按一下先讲下一行。后面先讲点写 Lua。

**对照**　tests/fixtures/floci.py · tests/fixtures/proxy.py · tests/fixtures/lambdas.py · pyproject.toml · tool.coverage.run

## 第 14 页　跑 20 个测试，次次都要重开 Floci？

**05:40–06:13**　页内按 2 下　开一次 Floci 同模型，每个测试有自己嘅名单。

如果每个测试都要等模型载入，我都唔想成日跑啦。session fixture 就係成轮测试只开一次。Floci 同本机模型都係咁开。中间有好多其他设置，睇最尾两行，pytest 用完先关个容器。咁会唔会上一个测试用咗个位，跟住就得返九个？每个测试都有自己张新表，我要十个就放十个，试满额就由零个空位开始。

**台上**　第一下指住成行 session fixture，第二下指 with 同 yield。呢度共用负责报名嘅 Floci。另有一个对照测试单独开 Floci，只用佢默认嘅文字回复。

**对照**　tests/fixtures/floci.py · floci_container。节录共用服务嘅开关，略去镜像摘要、容器名、端口、代理设置同健康检查。 · tests/fixtures/bedrock.py · model_container、model_internal_url · tests/fixtures/dynamodb.py · seats、bookings_table · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · tests/fixtures/dynamodb.py · bookings_table、seats。每个测试开一张新表，预设有 10 个空位。

## 第 15 页　两个地址，点解查到同一份名单？

**06:13–06:43**　页内按 2 下　电脑同容器用嘅地址唔同，连到嘅係同一份名单。

喺电脑上面，pytest 用本机地址同 Docker 分配嘅端口。Docker 将呢个端口接去 Floci 容器嘅 4566。去到 Lambda 个容器入面，localhost 指嘅就係个容器自己。要去 Floci，就用 Floci 个容器名同端口 4566。地址唔同，但两个请求都去到同一个容器，连张表嘅名都一样。所以 Lambda 登记完，pytest 喺外面查得到同一个编号。咁点样将个地址畀 Lambda？

**台上**　先指中间同一份名单。第一下讲左边 pytest 点连，第二下讲右边 Lambda 点连。两支箭嘴都指向 Floci，表示边个搵佢做咩。

**对照**　tests/fixtures/floci.py · floci_endpoint 用 get_container_host_ip() 同 get_exposed_port(4566)，floci_internal_url 用容器名同 4566。 · tests/fixtures/lambdas.py · booking_functions

## 第 16 页　Lambda 点知要连 Floci？

**06:43–07:21**　页内按 3 下　测试开 Lambda 嗰阵先畀佢本机地址，报名程式唔使改。

如果程式写死咗去 Floci，上到 AWS 咪要再改？我将设置留到开 Lambda 嗰阵先畀。第一组係表名同模型名，报名程式用 pydantic-settings 读。表名就係 pytest 等阵自己查嗰张。第二组係地址，AWS SDK 就识得将请求送去 Floci。最后叫佢经 OpenResty，同埋只试一次。一阵见到交咗两次表，就知道係助手再试。咁报名程式入面要改啲咩？

**台上**　第一下指表名同模型名。第二下指容器入面用嘅地址。第三下指 OpenResty 同 SDK 只试一次。呢啲设置由 pytest 开 Lambda 嗰阵传入。

**对照**　tests/fixtures/lambdas.py · booking_functions。环境节录，另有 Bedrock 单独地址同测试名。 · src/settings.py · src/handler.py · src/models.py · Request、BookingRequest、BookingResult · [docs.aws.amazon.com](https://docs.aws.amazon.com/sdkref/latest/guide/feature-ss-endpoints.html)

## 第 17 页　报名程式入面，使唔使写死 Floci 个地址？

**07:21–07:54**　页内按 2 下　测试畀地址，报名程式照用同一个 AWS SDK。

头先开 Lambda 嗰阵，我已经话咗畀 AWS SDK 知今次要去 Floci。睇上面，Lambda 将 Session 同表名传畀 BookingStore。Session 记住今次用边套 AWS 设置。再睇下面，BookingStore 係个 Pydantic 模型，表名唔可以留空。要写名单嗰阵，佢先用自己个 client 属性攞 DynamoDB 客户端。呢度冇写死 Floci，亦冇一个掣话依家係咪做紧测试。咁负责报名嘅模型，喺本机又试到啲咩？

**台上**　第一下框住传入 Session 同表名嗰几行。第二下框埋成个 client 调用。read_timeout 设咗两秒，一阵会试等唔到回复嗰种情况。

**对照**　src/handler.py · handle · src/settings.py · Settings · src/booking.py · BookingStore.client。节录字段同方法，省略说明、model_config 同类型检查注释。 · tests/fixtures/lambdas.py · booking_functions

## 第 18 页　模型拣咗报名工具，小林报咗名未？

**07:54–08:38**　页内按 1 下　模型拣咗工具，下一步要由助手执行，名单先会变。

今次净係问模型。第一句，我确认报名，帮我留一个位。Qwen 话要用 reserve。第二句，我净係问吓，唔报名。佢就用文字答。第一句收到用工具嘅要求，咁小林报咗名未？我哋停喺模型答完嗰步，执行工具嘅次数係零。pytest 查张表，零笔报名，十个位仲喺晒度。头先真正交表嗰次，係 Strands 叫咗工具，报名程式先至去登记。

**台上**　跑 model，指住 toolUse 同普通文字回复。问仲有几个位，按一下先揭结果。答问先开 words，示范 Floci 默认回文字，攞唔到编号。

现场第 2 段，按 Enter　`uv run --locked demo.py model`　[睇输出](demo-output.md#model)

答问用　`uv run --locked demo.py words`　[睇文字对照](demo-output.md#words)

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_stub.py · test_text_only_reply_cannot_complete_booking · src/agent.py · BookingAgent.run、reserve、submit · tests/fixtures/bedrock.py · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · [github.com](https://github.com/ggml-org/llama.cpp) · [strandsagents.com](https://strandsagents.com/docs/user-guide/concepts/tools/python-tools/)

## 第 19 页　小林收到编号，点解仲未有覆盖率报告？

**08:38–09:08**　页内按 2 下　报名完成，运行报名程式嘅容器仲等紧下一份表。测试要主动叫佢储低记录。

返到真正报名嗰个测试。净係喺自己部机开 coverage.py，睇到嘅係 pytest 点交表。处理报名嘅 Python 喺 Lambda 容器入面。佢收到表，交畀 handle 做，做完就覆小林，跟住继续等下一份表。小林收到编号，里面个程式仲未收工。咁我点样叫佢而家储低份记录？

**台上**　由左读到右。第一下指住小林收到编号，第二下讲个容器继续等请求。今次讲一次正常报名。

**对照**　tests/test_booking.py · lambda_client.invoke · tests/fixtures/lambdas.py · lambda_image、booking_functions · src/handler.py · handle · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/lambda.md)

## 第 20 页　点样用 coverage.py 包住 Lambda？

**09:08–09:38**　页内按 2 下　喺 Docker 启动指令加 coverage run，再用 USR1 指定几时储存。

我用返 AWS 嘅 Python 3.14 Lambda 镜像。下面嗰个 awslambdaric 就係负责收表、叫 handle 做嘢嗰个程式。喺佢前面加 coverage run，由启动开始就记低行过边几行。再加 save-signal，等阵我畀个 USR1 信号佢，佢就会储低记录，唔使等到成个程式停。

**台上**　第一下指 coverage run 包住 Lambda 运行程序。第二下讲收到 USR1 先储存。开 Lambda 嗰阵，pytest 用 ImageConfig 指定 src.handler.handle。

**对照**　tests/fixtures/lambdas.py · lambda_image 入面嘅 Dockerfile。长指令分行展示，略去镜像摘要同安装依赖。 · tests/fixtures/lambdas.py · booking_functions 用 ImageConfig 指定 src.handler.handle。 · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)

## 第 21 页　删容器之前，点样攞返覆盖率记录？

**09:38–10:10**　页内按 3 下　容器仲运行紧，都可以先储低记录再删。

依家要攞返份记录。测试完嗰阵，pytest 经 Docker 发 SIGUSR1 畀 Lambda 容器。头先个设置就係话，收到呢个信号，即刻储低份记录，程式可以继续跑。等佢写完，我就将记录复制返自己部机，最后先删个容器。每个容器各有一份，最后会合埋一份报告。问题係，点知边份记录属于边个测试？

**台上**　指住右边部电脑，跟住信号去左边，再跟份记录返嚟。留意删容器排最后，测试失败都要收返记录。

**对照**　tests/fixtures/lambdas.py · lambda_image、_collect_coverage、booking_functions · pyproject.toml · parallel = true · mise.toml · test · demo.py · coverage combine

## 第 22 页　点知边个测试用过呢个 Lambda？

**10:10–10:37**　页内按 2 下　将测试名跟埋入 Lambda，记录就有名可以对。

如果只係攞返一堆档案，我点知边份係边个测试？pytest 一早就知道自己跑紧边个测试。由 request.node.name 攞到个名，连埋今次用嘅参数。开 Lambda 嗰阵，将佢放入 COVERAGE_CONTEXT。要开两个 Lambda，就两个都畀同一个名。

**台上**　第一下讲测试名点嚟。第二下讲开 Lambda 嗰阵放落 COVERAGE_CONTEXT。一个测试开两个容器，两个都记低同一个名。

**对照**　tests/fixtures/lambdas.py · test_function_name、booking_functions。节录创建时传入嘅测试名。 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 23 页　打开覆盖率报告，去边度睇测试名？

**10:37–10:58**　页内按 3 下　报告入面每一行都可以查返边个测试行过。

呢度只计 src 入面我哋写嘅 Python 代码，连埋分支一齐计。coverage.py 会记低边个测试行过边行。合并完啲记录，打开 HTML 报告，撳嗰行隔篱嘅数字，就见到测试名。

**台上**　三下分别指住范围、测试名同网页设置。跟住用「换个 Lambda 再交同一份表」做例子。

**对照**　pyproject.toml · tool.coverage.run、tool.coverage.html · tests/fixtures/lambdas.py · 容器用 COVERAGE_FILE 指定 /tmp/coverage/.coverage，复制返本机先合并。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 24 页　两个 Lambda，点解报告得一个测试名？

**10:58–11:23**　页内按 3 下　换咗个 Lambda 继续试，份报告照样认得係同一个测试。

假设小林报咗名，但收唔到回复。我特登唔睇第一个 Lambda 嘅回复，换第二个 Lambda 再交同一份表。两个容器各自记一份，个测试名一样。合并之后，你喺报告见到嘅就係一个测试名。

**台上**　由左至右跟住黄色标签。两个 Lambda 各自储低一份记录。佢哋都用同一个测试名，合埋之后就係 1 ctx。

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · tests/fixtures/lambdas.py · test_function_name、booking_functions · src/booking.py · BookingStore.reserve · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 25 页　17 个测试都过，点解仲有两行未试？

**11:23–11:53**　页内按 2 下　第 98 行读返原编号，第 99 行交返畀小林。

我留起三个要攞返原编号嘅测试，另外十七个都过晒。上面红色两行，第一行喺名单读返原本个编号，第二行将佢交返畀小林。两行都冇行过。跟住我净係跑换个 Lambda 再交表嗰个测试。第 99 行隔离就多咗个 1 ctx。撳开，见到个测试名。虽然用咗两个 Lambda，都係同一个测试。

**台上**　上图係 gap 报告第 98 同 99 行。第一下揭开 restart 报告，第二下讲 1 ctx 数测试名。下一页即场跑 restart。

预演或答问用　`uv run --locked demo.py gap`　[睇输出](demo-output.md#gap)

**对照**　demo.py · gap、restart · output/htmlcov/gap 同 output/htmlcov/restart · src/booking.py 第 99 行。全套报告显示 3 个 context。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 26 页　换个 Lambda 再交，攞唔攞得返原本个编号？

**11:53–12:33**　页内按 1 下　第二个 Lambda 认得同一份表，交返名单上面原本个报名编号。

睇左边，两个容器编号唔同，肯定换过个 Lambda。第一次睇到小林已经喺名单，我记低个报名编号，唔睇助手覆咗咩。跟住交返同一份表。睇右边，今次收到个编号，同头先喺名单抄低嗰个一样。查多次，得一笔，仲有九个位。就算个助手换咗，登记嗰份资料仲喺度。

**台上**　切去终端跑 restart。先对左边两个短编号，再对右边两个长编号，最后按一下。下一步试吓助手自己等唔到回复会点。

现场第 3 段，按 Enter　`uv run --locked demo.py restart`　[睇输出](demo-output.md#restart)

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · presentation/demo-output.md · restart · output/htmlcov/restart · src/booking.py 第 99 行

---

## 第 27 页　小林等唔到回复，到底报咗名未？用 OpenResty 试两种超时

**12:33–12:41**　直接讲，唔使按键　同样係等唔到回复，可能报咗名，亦可能未报。

头先我自己唔睇个回复。今次试真啲，如果报名助手真係等极都等唔到，佢点算？

**台上**　请大家估下，冇回复可唔可以当报名失败。

## 第 28 页　几时要再交一次？几时应该停？

**12:41–13:07**　页内按 1 下　同样係超时，第一次可能已经扣咗位。再交同一份表，最后都只可以扣一个位。

新申请撞正满额，就停低，报返冇位。已经登记咗嗰个再交呢？就算最后一个位係佢订嘅，佢都应该攞得返张飞。写名单第一次等唔到回复，助手先会再试一次。第二次都超时，调用嗰边就收到 ReadTimeoutError。睇中间两行，同样係收唔到回复，可以係未登记，亦可以係已经扣咗位。点样先可以次次都试到？

**台上**　第一行係新申请，抛出 SoldOut。最后一行保留 ReadTimeoutError。按一下框起中间两行，两种情况各自由十个空位开始。

**对照**　tests/test_booking.py · test_sold_out_booking_leaves_no_record_or_receipt · tests/test_recovery.py · test_retry_reserves_one_seat、test_two_timeouts_stop_without_a_receipt · src/agent.py · BookingAgent.run、submit · tests/test_concurrency.py · test_two_lambdas_submit_the_same_confirmation · src/handler.py · 冇提出留位就报 BookingNotCompleted · src/booking.py · BookingStore.reserve

## 第 29 页　点样每次都试到「扣咗位，收唔到回复」？

**13:07–13:36**　页内按 2 下　OpenResty 用 Lua 拖慢第一次写入或者回复。pytest 另行查名单，核对实际结果。

人手试，你可以试足一日都撞唔到登记完先至超时。我喺报名程式同 DynamoDB 中间放个代理，叫 OpenResty。佢可以行 Lua 呢种程式语言。用几行 Lua，就拣到係份表迟啲交，定係登记完先拖慢个回复。下面条线就畀 pytest 直接查名单，唔经呢个代理。

**台上**　第一下指住 pytest 直接查表，第二下指住两种情况嘅参数。同一个测试，用两种情况各跑一次。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat · tests/fixtures/proxy.py · fault_proxy_image、fault_lua、fault_proxy_container · [openresty.org](https://openresty.org/en/)

## 第 30 页　点样指定喺登记前定登记后超时？

**13:36–14:09**　页内按 2 下　pytest 先拣登记前定登记后超时，OpenResty 收到请求先行 Lua。

上面係准备。头先我拣咗登记前定登记后超时，pytest 就将嗰个值写落 fault.lua。写完重开今次测试嘅 OpenResty，等佢准备好。去到呢度，小林仲未交表。下面係真係交表嗰阵，OpenResty 收到请求就行呢份 Lua。要拖慢嗰四秒，係呢个时候先发生。

**台上**　第一下指住 fault 由上页个参数填入，重启代理之后等 /health 回 200。第二下指住 access_by_lua_block，讲收到请求先执行。每条测试有自己嘅档案。

**对照**　tests/test_recovery.py · fault_lua.write_text、restart 同 HttpWaitStrategy。节录，下一页展开 Lua。 · tests/fixtures/proxy.py · fault_proxy_image 嘅 nginx.conf、fault_lua 同 fault_proxy_container

## 第 31 页　登记前超时　再交先扣位，最后剩 9 个位

**14:09–14:42**　页内按 3 下　第一次冇交到份表，第二次先至真係扣位。

报名程式只肯等两秒。第一次交表畀 OpenResty 拦住，等足四秒，最后都冇交去 Floci。两秒一到，报名程式已经话等唔切。嗰阵十个位仲喺度。助手再交，OpenResty 认得第一次拦过喇，今次就放行。小林呢个时候先至报到名，十个位变九个。

**台上**　第一下讲只拦住第一次写入。第二下讲程式等两秒，OpenResty 拖四秒，名单仲有十个位。第三下先讲再交嘅结果。两次请求可以有一段时间重叠。

预演或答问用　`uv run --locked demo.py timeouts`　[睇输出](demo-output.md#timeouts)

**对照**　tests/test_recovery.py · timeout-before-commit。Lua 节录，略去只拦第一次写入嘅判断、日志同登记后拖慢回复嘅部分。 · src/booking.py · BookingStore.client，read_timeout=2 · tests/fixtures/lambdas.py · AWS_MAX_ATTEMPTS = 1

## 第 32 页　登记后超时　第一次已经扣咗位

**14:42–15:25**　页内按 3 下　今次特登将重交当新报名。第一次已经扣咗一个位，重交再扣多一个，pytest 即刻报错。

今次我调转做，畀第一份表去到 Floci。收到 200，已经登记咗，十个位变咗九个。OpenResty 扣住个回复，等四秒先覆，报名程式只等两秒，所以助手又交多次。依家试一个我特登改错嘅版本。小林撳一次，估吓仲有几个位？睇终端，应该係九，点解得返八嘅？

**台上**　跑 bug。第一下指住 Floci 成功登记。第二下指出迟四秒先覆。见到 assert 8 == 9，先按第三下揭开错误结果。

现场第 4 段，按 Enter　`uv run --locked demo.py bug`　[睇输出](demo-output.md#bug)

**对照**　tests/test_recovery.py · 登记后超时嘅 Lua 节录。略去读取请求同写入日志，合并请求参数做一行。 · demo.py · bug 喺副本用 self._call_ids[-1] 取代 self.confirmation_id。 · presentation/demo-output.md · bug

---

## 第 33 页　同一份表交两次，点样认得係同一次报名？

**15:25–15:33**　直接讲，唔使按键　要分清楚係同一份申请再交，定有人新报名。

小林只撳过一次确认，份表就有个确认号。助手叫咗两次工具，每次都有个新编号。咁应该用边个认返份表？

**台上**　请台下估吓，应该用边个编号认返份表。

## 第 34 页　认返同一份报名表，要用边个编号？

**15:33–16:15**　页内按 2 下　交两次表，工具嘅调用编号有两个。认返同一份表，要用确认号。

上面头几行，助手问完模型，睇吓有冇新嘅工具调用。净係答咗一句说话，程式就唔会写名单。睇红框，呢度个负一即係拎最后一次调用嘅编号。第一次交表，十个位变九个。超时再交，调用编号变咗，程式以为又多一份报名，剩返八个。下面改用小林撳确认嗰阵份表嘅确认号。同一份表再交，确认号冇变，就可以攞返第一次登记嗰个报名编号。

**台上**　第一下指住 _call_ids[-1]，讲每次叫工具都会有个新编号。第二下揭开 confirmation_id，指住 10、9、9。下一页再跑返同一个超时测试。

**对照**　src/agent.py · BookingAgent.submit 节录。reserve 记低工具调用编号，submit 用份表嘅确认号写入名单。 · demo.py · variant 嘅 bug 同正常版只差写入时用边个编号。 · src/booking.py · BookingStore.reserve · tests/test_recovery.py · test_retry_reserves_one_seat

## 第 35 页　改用份表嘅确认号，仲会唔会扣多一个位？

**16:15–16:54**　页内按 1 下　沿用同一个测试，改返报名程式。助手交咗两次表，只扣一个位。

我冇改测试，照旧等第一次登记完先拖慢个回复。你睇，助手用咗两次工具，但係名单得一笔，仲有九个位。再对埋上面两行，第一次登记嗰个编号，同助手第二次交表之后收到嗰个，完全一样。呢个先係小林可以用嘅报名编号。

**台上**　跑 fix。先对照上次嘅 8 同今次嘅 9，再指住两行一样嘅编号。按一下揭结果。计时用今次终端显示嘅数字。

现场第 5 段，按 Enter　`uv run --locked demo.py fix`　[睇输出](demo-output.md#fix)

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat[timeout-after-commit] · presentation/demo-output.md · bug、fix

## 第 36 页　由 98.24% 到 100%，补返边个情况？

**16:54–17:23**　页内按 1 下　补返三个测试，就试到读返原编号、再交返畀小林嗰两行。

第一轮十七个都过，但係漏咗两句同一个分支。加返登记后超时、换个 Lambda 再交、同一份表两边同时交。二十个测试都过晒。睇返第 99 行，依家有三个测试攞过原编号。呢个一百巴仙计嘅係我自己写嗰部分 Python。个模型听唔听得明另一种讲法，要另外试。

**台上**　第一轮 150 条语句加 17 个分支结果，167 除 170。第二轮 152 条语句加 18 个分支结果，170 除 170。按一下讲第 99 行嘅 3 ctx。

预演或答问用　`uv run --locked demo.py report`　[睇输出](demo-output.md#report)

**对照**　pyproject.toml · source = ["src"] · demo.py · report · output/htmlcov/report/index.html · 20 个测试，其中 19 个用 Lambda · presentation/demo-output.md · gap、report 两轮 TOTAL。

---

## 第 37 页　代码覆盖率有 100%，你敢唔敢交畀客户用？

**17:23–17:31**　直接讲，唔使按键　就算每行都行过，都要答返客户最关心嘅问题。

假设啱啱个报告係你嘅，个客问你，听朝开畀人报名，得未？你仲想试啲咩？

**台上**　等台下举一个例子。

## 第 38 页　交畀客户之前，仲有咩要试？

**17:31–18:02**　页内按 1 下　想知几千人一齐用顶唔顶得顺，要做压力测试。呢次只验证咗本机嘅行为。

个客问，几千人一齐报名，顶唔顶得顺？我会话，未试过。今次最多试过两个人争最后一个位。上线之前我仲要用返正式模型试客户啲讲法，去 AWS 试权限同断线。真係想答几千人个问题，就要喺测试环境模拟咁多人一齐入嚟，量吓要等几耐，对埋人数同扣咗几个位。至于小林张飞用唔用得，本机已经试得到。

**台上**　先答容量仲未试过。讲完两行，按一下讲做压力测试要睇啲咩。翻页返去开场嗰个电话。

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_recovery.py · test_retry_reserves_one_seat · 今次只用本机模型同本机 AWS 接口，冇做正式环境测试。 · tests/test_concurrency.py · 两个 Lambda 争最后一个位。

## 第 39 页　小林明明报咗名，点解仲入唔到场？

**18:02–19:46**　页内按 2 下　净係数人数同空位，睇唔出小林收到嘅编号啱唔啱。

返去开场嗰个电话。个客话，小林喺门口，有张飞都入唔到场。究竟边度出咗事？我特登改错咗一行，睇吓头先嗰啲测试捉唔捉到。第一次登记成功，回复未返到，助手又交咗一次。名单得一个小林，仲有九个位。有冇问题？如果我做完净係数一数，就会以为可以交货。睇吓门口份名单，编号係 6667 开头。小林手机嗰个呢？12f4 开头。名单冇呢个编号，门口点会验到？原来助手第二次交表嗰阵，程式畀咗个新编号佢，冇攞返原本嗰个。唔使叫小林报多次，核对返资料，搵返登记嗰个编号就得。咁边一行测试捉到呢个错？

**台上**　到呢页即刻按 Enter 跑 wrong。等紧嗰阵打开正常版报告第 99 行嘅 3 ctx，讲返嗰三个测试。第一下对比画面两个预演编号，第二下解释点解门口搵唔到。下一页睇埋断言，跑完先返终端对同一轮嘅两个编号。

现场第 6 段，按 Enter　`uv run --locked demo.py wrong`　[睇输出](demo-output.md#wrong)

**对照**　demo.py · wrong。喺临时副本将 return original_id 改成 return booking_id。 · presentation/demo-output.md · wrong。登记后超时嗰次预演嘅两个编号。 · tests/test_recovery.py · test_retry_reserves_one_seat。门票代表回传嘅报名编号。

## 第 40 页　覆盖率有 100%，pytest 点解仲会报错？

**19:46–20:20**　页内按 3 下　coverage.py 睇边行执行过，pytest 帮你对返个结果係咪用户想要嘅。

报告话派编号嗰行行过。个编号啱唔啱，靠呢两句验。第一句问仲有冇九个位？有，过。第二句问，名单上面唯一嗰个编号同小林收到嗰个一唔一样？唔一样，呢度就捉到喇。二十个测试有三个捉到同一个错，就係头先留起嗰三个。改返之后，点知小林真係入到场？试埋扫飞。

**台上**　第一下睇空位，第二下框出对编号嗰句，第三下睇成套结果。等终端出现 3 failed, 17 passed，确认两个编号唔同。后面转用正常版验飞。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat[timeout-after-commit]。节录两句断言。 · presentation/demo-output.md · gap、wrong。 · demo.py · wrong 同时保留 pytest 退出码同覆盖率报告。

## 第 41 页　同一张飞扫两次，放几个人入场？

**20:20–21:04**　页内按 2 下　有张真飞都只可以入一次场。验完飞，仲要睇名单同空位。

头先对完编号，依家试埋门口会点做。假设你係门口职员，小林拎住个错编号，当然入唔到。换返名单上面嗰个，未用过，放佢入场。咁佢将张飞截个图传畀朋友呢？再扫同一个编号，系统见到张飞用过，唔会再放人入去。入咗场之后退飞呢？都唔得。pytest 打返同一个 Lambda 嘅验飞同退飞接口，再独立查名单。小林只入咗一次，空位仲有九个。如果佢未入场就想退飞呢？

**台上**　即刻按 Enter 跑 tickets。第一下畀小林入场，第二下揭开重复扫飞嘅结果。终端先睇第一段，下一页接住睇取消同同时验飞。测试用接口，冇接实体闸机。

现场第 7 段，按 Enter　`uv run --locked demo.py tickets`　[睇输出](demo-output.md#tickets)

**对照**　tests/test_tickets.py · test_ticket_admits_one_person_once · src/models.py · CheckIn、CancelBooking · src/booking.py · BookingStore.check_in · presentation/demo-output.md · tickets

## 第 42 页　退飞掣撳咗两次，会唔会变咗 11 个位？

**21:04–21:45**　页内按 3 下　退两次都只退一个位。验飞同退飞撞埋一齐，只可以得一边成功。

换个情形，小林未入场，临时有事要退飞。原本十个位，报完名剩九个，退完就有返十个。如果佢撳多次呢？同一张飞已经取消咗，唔可以加到十一个。再难少少，门口扫紧张飞，手机又撳退飞。边个快我唔知，但得两种结果合理。验飞先，就仲有九个空位。退飞先，就有返十个，张飞唔再用得。pytest 开两个 Lambda 一齐试，最后自己对名单同空位。下次 AI 改写入面个函数，呢啲要求会唔会变？

**台上**　前两下跟住空位数。第三下睇表，返终端睇今次边个成功。呢度係两次独立测试。并发嗰次唔要求边个先，亦冇假设同时发出就一定同时到数据库。

**对照**　tests/test_tickets.py · test_cancel_returns_one_seat_once、test_check_in_and_cancellation_cannot_both_succeed · tests/test_validation.py · test_failed_seat_return_keeps_the_ticket_valid · src/booking.py · BookingStore.cancel · presentation/demo-output.md · tickets

## 第 43 页　净係改个函数名，20 个测试照样过

**21:45–22:14**　页内按 2 下　内部改名，20 个测试一行都唔使改。

我用返正常版，净係将储存报名嗰个方法由 reserve 改名做 reserve_seat。如果个测试要扮呢个方法，改个名都要跟住改。依家我由外面交表、查名单、验飞、退飞。要求一样，二十个测试一行都冇改，全部照过。咁如果成个后端换埋另一种语言呢？

**台上**　第一下讲测试一行都冇改，二十个全部通过。第二下讲黑箱测试点解用得返。呢度只用 refactor 嘅预演。改嘅係 BookingStore 个方法，助手畀模型用嘅工具仲係叫 reserve。

预演或答问用　`uv run --locked demo.py refactor`　[睇输出](demo-output.md#refactor)

**对照**　demo.py · refactor。只喺副本改 BookingStore.reserve 同调用佢嗰行。 · presentation/demo-output.md · refactor。

## 第 44 页　我平时唔係写 Python，今日学嗰套用唔用得着？

**22:14–22:50**　页内按 1 下　写测试同写后端可以用唔同语言。要睇后端行过边段代码，就喺后端开覆盖率。

用得。门口个职员对编号嗰阵，边会理个系统用咩语言写？我写测试嗰阵，一样可以由外面睇。只要两个接口同资料格式冇变，测试点交表、点查、预期见到乜都可以保留。打包同开服务嗰部分就跟住后端改。pytest 喺外面试，想知里面行过边段代码，就要用返嗰种语言嘅工具。Go 同 Rust 编译嗰阵开，Node.js 同 Java 可以启动嗰阵开。我用同一条 pytest 测试，分别试过呢四种语言嘅小程序，第一次报名同重交都试过。有人会问，咁编译完剩返一个执行档，又点睇到行过边几行呢？

**台上**　先答用得。呢度重用嘅係验收步骤。打包同开服务就跟后端改，量覆盖率亦要用返对应嘅工具。讲完表格按一下。

**对照**　presentation/coverage.md · 四种语言嘅记录点攞。 · [go.dev](https://go.dev/doc/build-cover) · [nodejs.org](https://nodejs.org/api/cli.html#node_v8_coveragedir) · [www.jacoco.org](https://www.jacoco.org/jacoco/trunk/doc/agent.html) · [doc.rust-lang.org](https://doc.rust-lang.org/rustc/instrument-coverage.html)

## 第 45 页　譬如我写 Rust，编译完仲点睇覆盖率？

**22:50–23:30**　页内按 2 下　编译时加记录功能。用同一个执行档试两个情况，合并记录就知漏咗边行。

拣 Rust 做个例子，因为佢同 Go 一样，编译完可以直接跑个执行档。试嘅仲係头先嗰条规则，第一次畀个新编号，再交就用返原本嗰个。呢个 Rust 程序得十行，编译嗰阵开覆盖率。编译完未有成绩住。直接跑个执行档，正常结束就会有一份记录。头一转我净係试第一次报名，十行行咗八行。咦，畀返原本个编号嗰行，一次都冇行过喎。咁我唔使再编译，用返同一个执行档试多次，今次畀返原本个编号佢。合埋两份记录，十行都行过晒。呢度数行数，头先 Python 连分支都计埋，个百分比唔好直接比较。最抵係我冇写第二套测试，试完个结果，顺便就知原来漏咗再交嗰段。返到我哋个报名系统，又点样串埋一齐呢？

**台上**　第一下加埋重交同合并结果，第二下睇记录点处理。冇跑 cargo test，亦冇喺程序加写档代码。要用版本配合嘅 LLVM 工具。长期开住嘅服务要趁容器仲喺度储存同取回记录，唔可以假设删容器一定有档。

**对照**　presentation/coverage.md · Rust 实跑步骤同数字。 · [doc.rust-lang.org](https://doc.rust-lang.org/rustc/instrument-coverage.html) · [go.dev](https://go.dev/doc/build-cover) · [clang.llvm.org](https://clang.llvm.org/docs/SourceBasedCodeCoverage.html)

---

## 第 46 页　今日学咗啲咩？

**23:30–23:38**　直接讲，唔使按键　由人手试一次报名，讲返点样将成个过程写成测试。

今日学咗啲咩？谂返转头，头先咁多段示范，其实都係由我平时点样人手试开始。

**台上**　停一停，等大家谂返自己平时会点试，再揭去下一页。

## 第 47 页　平时人手点样试，pytest 就照样做

**23:38–24:25**　页内按 3 下　pytest 先代小林报名，再帮主办方查名单。就算助手超时再交表，一样要对得上原本个编号。

平时我会点试？先扮小林交表，再扮主办方查名单。依家呢两步都交畀 pytest。Floci 喺我部机模拟 Lambda、Bedrock 同 DynamoDB，Strands 经 Bedrock 接口问本机嘅 Qwen。最难试係名单已经有小林个名，但助手收唔到回复。我用 OpenResty 喺写入之后拖慢回复，等助手再交同一份表。跟住 pytest 直接查名单。得一笔报名，仲有九个位。编号对得上，仲要验张飞只可以入一次场。如果小林冇去，退飞撳两次，都只可以退一个位。最后睇 coverage.py，就知边个测试行过重交嗰几行。讲到尾，做 FDE 要一脚踢，有边几样嘢係我听日都想继续用嘅？

**台上**　先沿蓝色箭嘴讲小林点报名。第一下讲写入后超时。第二下由 pytest 沿绿线指去 DynamoDB，对笔数、空位同编号。第三下讲 coverage.py 点样帮我搵漏咗嘅情况。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat。 · tests/fixtures/proxy.py · OpenResty 同 Lua。 · tests/fixtures/lambdas.py · 每个测试用自己嘅 Lambda，带埋测试名。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html) · tests/test_tickets.py · 门口验飞同退飞，分别用独立名单。

## 第 48 页　AI 一日改五次，我仲使唔使人手试五次？

**24:25–25:00**　页内按 4 下　由用家点验收开始，接口照旧就重用测试。趁改完仲记得，睇覆盖率补返漏咗嘅情况。

一开头我话，AI 一日帮我改五次，我又要人手试五次？做 FDE 要一脚踢，我会将平时点验收写成测试。小林张飞入到场，再扫就唔放行。只要接口照旧，里面点改都可以再跑。点解我觉得追到一百巴仙咁抵？横掂都要试，同一轮就知漏咗重交。趁我仲记得点解咁写，即刻补就最悭时间。听日返到去，拣一件你次次都要人手试嘅事，写成你第一个端到端测试。多谢大家！

**台上**　第一下讲用家点验收，第二下讲改完照跑，第三下讲点解趁早补返最抵。最后一下留畀大家谂自己个例子，开五分钟答问。

**对照**　presentation/demo-output.md · book、gap、report、refactor。100% 只计 src 入面嘅 Python 语句同分支。 · [github.com](https://github.com/alex-au-922/agent-e2e-testing-with-pytest)
