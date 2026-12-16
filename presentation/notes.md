# 用 AI 写代码，还是要测端到端

[PowerPoint](agent-e2e-guangzhou.pptx) · [台上提示](../PRESENTER.md) · [本机预演](demo-output.md)

48 页全部放映。讲解连示范预 25 分钟，另留 5 分钟答问。时间由封面开始计，系编排预算。页内按键只计分步显示，翻页要再按一下。每段现场示范喺终端按一次 Enter，唔计入投影片嘅按键。

## 第 01 页　用 AI 写代码，还是要测端到端

**00:00–00:13**　直接讲，唔使按键　听到 AI 改得愈快，自己要验嘅版本就愈多。

大家好，我系 Alex。AI 一日帮你改五版，听落好快。五版都要你自己验呢？假设你今日要交一套报名系统，开场前收到呢个电话。

**台上**　讲到「自己验」停一停，再带入假设嘅客户现场。

**对照**　AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

## 第 02 页　开场前十分钟，小林张飞验唔到

**00:13–00:45**　页内按 1 下　知道边个负责验收，同点解客户有问题会揾返你。

我系 Alex，平时喺香港搞 Python 聚会。假设你今日喺客户现场做工程师，即系呢场讲嘅 FDE。早上你同主办方倾点样报名，下午你改系统，最后都系你自己试。呢一刻门口排紧队，主办方打畀你。小林手机有张飞，点解门口张名单对唔到号？

**台上**　先介绍自己。指住右边讲呢个假设场景，按一下先读主办方个问题。

**对照**　假设嘅客户现场。测试验报名、余位同编号，冇模拟现场闸机。 · demo.py · wrong、bug

---

## 第 03 页　点解喺本机做端到端测试？100% 覆盖率够唔够交货？

**00:45–00:55**　直接讲，唔使按键　开头就讲清楚点样省返重复验收嘅时间，同点样揾出自己漏试嘅地方。

先查小林份申请，唔好开多一单。你想每次改完都验到呢一步，要用几多时间？试过一次，又点知有冇漏？

**台上**　先讲点样快啲知道有冇改错，再讲点样睇覆盖率。

## 第 04 页　AI 一日改五版，你要人手试五次？

**00:55–01:34**　页内按 2 下　认得驻场工程师每次改完都要重复做嘅工作，知道边几步可以交畀 pytest。

FDE 全写系 Forward Deployed Engineer，即系跟客户现场交付嘅工程师。假设你由倾到改到验都一脚踢。AI 今日帮你写少咗好多代码，但你原来试一轮要部署、登入、交表，再同主办方夹时间去对名单。你唔将呢几步写成测试，AI 改得愈快，你手头要验嘅版本就愈多。我要一改完，喺自己部机就试得返成条路。

**台上**　第一下出人手成本，第二下出本机跑同一条测试嘅做法。

**对照**　一日改五版系假设。第 31、34 页用同一条测试对照改动前后。 · tests/test_booking.py · tests/test_recovery.py

## 第 05 页　代码覆盖率要几高先够？

**01:34–02:05**　页内按 2 下　识得追问派飞嗰行执行过之后，究竟派啱未。

同一条测试可以好快再跑一次，但我点知仲有边度未试？九成九听落好多，漏咗嗰行啱啱系超时之后派飞呢？覆盖率帮我哋揾漏测。要答门口嗰个电话，仲要对埋实际派咗边张飞。

**台上**　问大家边一行可以唔试。第一下出 100%，第二下出门口嗰条问题。

**对照**　pyproject.toml · tool.coverage.run · demo.py · report、wrong

---

## 第 06 页　点解要做黑箱测试？换转系你报名，你会点试？

**02:05–02:14**　直接讲，唔使按键　先跟住用家试一次，揾到外面睇得见嘅结果。

你自己试一个新系统，会打开源码数佢叫过几个函数，定系试下报名、睇下张飞用唔用得？

**台上**　由一张入场飞讲起，等大家先讲自己会点试。

## 第 07 页　人手点试，pytest 就照住嗰几步做

**02:14–02:51**　页内按 2 下　讲得出一次确认要有一笔报名，剩九个位，回执同名单同号。

假设一开始有十个位。你扮小林，按确认报一位，收到一张飞。跟住你扮主办方，打开名单，查到小林一次，数到剩九个位，再对张飞嘅编号。你有冇需要知里面个函数叫咩名？冇。用 pytest 做返同一轮，重写入面个函数都仲用得。

**台上**　第一下出自动测试嗰行。请台下讲出要比对边两边嘅号码，第二下揭答案。

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat · tests/fixtures/dynamodb.py · seats、bookings_table

## 第 08 页　Strands Agent 收到报名，边个负责扣位？

**02:51–03:36**　页内按 3 下　认得模型、执行工具嘅助手同储存报名嘅地方。

小林按确认，系统先畀呢份申请一个确认号。中间个浅色框系报名 Lambda，即系接到请求先做嘢嘅程式。入面个机械人系 Strands Agent，即系帮小林做事嘅助手。佢问模型，模型可以要求用报名工具。Strands 叫 Python 工具执行，工具先至会落笔。DynamoDB 就系门口张名单同余位放埋一齐嘅地方。最后，程式将工具攞到嘅号码直接畀返小林。

**台上**　第一下出模型嘅要求，名单仲未变。再按一下追到工具写入。最后对回执同名单。确认号认返同一份申请，报名编号就印喺张飞上面。

**对照**　src/handler.py · handle · src/agent.py · BookingAgent.run、BookingAgent.reserve · src/booking.py · BookingStore.reserve

---

## 第 09 页　用 AWS 模拟器 Floci，点样喺本机由交表验到名单？

**03:36–03:45**　直接讲，唔使按键　讲得出点解要连埋 Lambda 同张名单一齐测。

如果我只叫个假工具答成功，点知报名名单真系加咗一笔？今次由外面交表，叫 Floci 喺 Docker 开返头先个报名 Lambda。

**台上**　下一页指住报名、问模型、写名单三个接口。

## 第 10 页　Floci 喺本机模拟三个 AWS 接口

**03:45–04:26**　页内按 2 下　跟到请求由 pytest 入 Lambda，点样问模型、写名单，再由测试独立查表。

Floci 喺本机扮演三个 AWS 服务。左边嘅 pytest 扮小林，调用 Lambda 嘅 Invoke 接口。Floci 喺 Docker 开个容器，里面跑我哋个 Strands Agent。上面条线经 Bedrock 将问题交畀 llama.cpp 跑嘅 Qwen。下面条线由报名工具写入 DynamoDB。最后睇绿色条线，pytest 直接问张表，核对返助手派嗰张飞。

**台上**　先指橙色 Lambda，再按一下睇佢问边个同写去边。最后一下揭开 pytest 点样绕过助手自己查表。

**对照**　src/handler.py · handle · tests/fixtures/lambdas.py · booking_functions · tests/test_booking.py · lambda_client.invoke、dynamodb_client.scan · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · Qwen 图标 © 2023 LobeHub，MIT 许可见 presentation/NOTICE.md

## 第 11 页　人手试一次报名，点写成 pytest 测试？

**04:26–05:23**　页内按 3 下　睇到交表、查名单同断言点样对返人手验收嗰几步。

第一步，pytest 扮小林。lambda_client.invoke 真系经网络交一份申请。第二步，手上已经有回执，都要扮主办方自己去查名单。最后核对剩九个位。右边个列表只可以有一个编号，仲要同回执一模一样。如果我用 mock 写死入面要叫边个函数，AI 改个名，条测试就要跟住改。

**台上**　逐下指住 invoke、scan、三行 assert。表里有一行余位，另外一行先系报名。再跑 book，对住终端读两个相同嘅编号。

现场第 1 段，按 Enter　`uv run --locked demo.py book`　[睇输出](demo-output.md#book)

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat。节录接口同断言，略去输入、解码、读数同打印。 · presentation/demo-output.md · book

---

## 第 12 页　Floci、OpenResty 同 coverage.py 喺本机测试各自做啲乜？

**05:23–05:33**　直接讲，唔使按键　知道启动服务、重现故障同量度代码分别靠边件工具。

条测试只有几个动作。咁几个 AWS 服务系边个开？我想试嗰次超时，点样次次都试得到？最后点知仲有边啲代码未试？

**台上**　下一页跟住每行左边个问题，由左读到右。

## 第 13 页　要试啲乜？边件工具帮到手？

**05:33–06:12**　页内按 2 下　由问题认出工具，再讲得出可以亲眼睇到咩结果。

你想用返 AWS 嘅接口，改 SDK 去边个地址，Floci 就接到。想一写完就收唔到回音，用 HTTP 代理 OpenResty，拣边个回复要延迟。想知有冇试过嗰行代码，coverage.py 帮我记埋测试名。左边系我要做嘅嘢，右边就系今次可以睇到嘅结果。

**台上**　一行一行揭。先睇佢嘅用途，后面几页再睇点设。

**对照**　tests/fixtures/floci.py · tests/fixtures/proxy.py · tests/fixtures/lambdas.py · pyproject.toml · tool.coverage.run

## 第 14 页　点样用 session fixture 共用 Floci？

**06:12–06:49**　页内按 3 下　知边啲资源只开一次，边啲要每次重新准备。

一条测试只想见到自己嗰张名单。唔代表我每试一次，都要重新载入个模型。session 讲紧由今次行 pytest 到佢跑完为止。pytest 先准备好 Docker 网络同模型地址，再用 Testcontainers 开 Floci。去到 yield，测试就可以用个容器。去晒最后一条先收。净系文字嗰个对照，会另开一个 Floci 接住模型请求。报名表就每条测试重新开，初始有十个位，试最后一位时改个数就得。

**台上**　按一下指住 session，再指住传入嘅模型地址，最后指住 yield。现场开 tests/fixtures/dynamodb.py 畀大家睇默认 10 个位。

**对照**　tests/fixtures/floci.py · floci_container，节录网络同模型地址。镜像略去 SHA256 摘要，省略代理开关同健康检查。 · tests/fixtures/bedrock.py · model_container、model_internal_url · tests/fixtures/dynamodb.py · seats、bookings_table · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md)

## 第 15 页　同一个 Floci，点解有两个地址？

**06:49–07:21**　页内按 2 下　明白点解唔可以将自己部机嘅 localhost 直接交畀 Lambda。

你喺电脑浏览器打 localhost，指紧自己部电脑。Lambda 喺容器入面讲 localhost，指紧佢自己。上面系畀电脑上嘅 pytest，用 Docker 分配嘅端口。下面系畀同一个网络里面嘅 Lambda，用 Floci 容器嘅实际名，同埋佢听紧嘅 4566。两个地址都系由同一个 fixture 攞。

**台上**　第一下睇主机地址同端口，再按一下睇 Lambda 用嗰个。下一页跟住第二个地址。

**对照**　tests/fixtures/floci.py · floci_endpoint、floci_internal_url。两个地址分行显示，端口由 get_exposed_port(4566) 取得。 · tests/fixtures/lambdas.py · booking_functions

## 第 16 页　点样叫 Lambda 用本机嘅 AWS 服务？

**07:21–08:04**　页内按 3 下　分得开部署时畀嘅设置同用家交嘅报名资料。

小林交嘅系确认号同报名要求。Powertools 嘅 event_parser 会用 BookingRequest 验呢两样。至于写边张表、问边个模型，就由 pydantic-settings 读部署设置。AWS SDK 自己识读服务地址、代理同最多试几次。你见到个 HTTP_PROXY，下一节先教佢点样拖慢一次回复。最多试一次嘅意思系 SDK 发完唔会自己重试。等阵你见到两次交表，系助手再叫工具。

**台上**　逐下指数据同模型、AWS 地址、代理同请求次数。打开 src/handler.py。上面 @event_parser 验用户交嘅资料，入面 Settings.model_validate({}) 读部署设置。

**对照**　tests/fixtures/lambdas.py · booking_functions。环境节录，另有 Bedrock 单独地址同测试名。 · src/settings.py · src/handler.py · src/models.py · BookingRequest、BookingResult · [docs.aws.amazon.com](https://docs.aws.amazon.com/sdkref/latest/guide/feature-ss-endpoints.html)

## 第 17 页　模型叫你交表，算唔算报咗名？

**08:04–08:52**　页内按 1 下　分开模型提出动作、Strands 叫工具同名单真系有记录。

先睇 floci_container 同 booking_functions。再睇 src/agent.py。同一个 BookingAgent 实例收到确认号，再将 self.reserve 交畀 Strands。模型只可以提议叫工具，唔可以自己拣确认号。今次单独问模型两句，唔接执行工具。第一句确认报名，佢想叫 reserve。第二句净系问吓，佢只回文字。对照第 11 页真系交表，今次名单会有几多人？

**台上**　打开 tests/fixtures/floci.py、tests/fixtures/lambdas.py 同 src/agent.py。跑 model，先听大家估。答问时可跑 words，睇 Floci 默认只回文字，助手会拒绝发回执。

现场第 2 段，按 Enter　`uv run --locked demo.py model`　[睇输出](demo-output.md#model)

答问用　`uv run --locked demo.py words`　[睇文字对照](demo-output.md#words)

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_stub.py · test_text_only_reply_cannot_complete_booking · src/agent.py · BookingAgent.run、reserve · tests/fixtures/bedrock.py · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · [github.com](https://github.com/ggml-org/llama.cpp) · [strandsagents.com](https://strandsagents.com/docs/user-guide/concepts/tools/python-tools/)

## 第 18 页　报名已经做完，点解 Lambda 仲喺度？

**08:52–09:27**　页内按 2 下　睇得出边个程序执行报名，点解交完一份表唔等于程序退出。

报名成功，pytest 收到个编号。但如果净系量度 pytest，就会漏咗真正写名单嗰段。Floci 喺左手边收起份表，右边容器入面有个客户端，叫 awslambdaric。佢拎表，交畀 handle 做，交返个结果，跟住继续问有冇下一张。交表已经做完，个 Python 程序仲喺度。

**台上**　先睇拎表，再睇 handle，最后指住第 6 步。要度入面嗰段，应该喺边度开 coverage.py？

**对照**　tests/test_booking.py · lambda_client.invoke · tests/fixtures/lambdas.py · lambda_image、booking_functions · src/handler.py · handle · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/lambda.md)

## 第 19 页　点样用 coverage.py 包住 Lambda？

**09:27–10:00**　页内按 4 下　理解点解改测试镜像嘅启动指令就可以量度同一份报名代码。

左边系 lambda_image 呢个 session fixture 写入 Dockerfile 嘅内容。用 Python 3.14 嘅 Lambda 镜像，将成份 src 放入去。开机先行 coverage run，后面接住嘅程式就系上一页中间嗰个客户端。Floci 开函数嗰阵，用 ImageConfig 话畀佢知收到报名就揾 src.handler.handle。中间嗰个 USR1，下一页会用到。

**台上**　先指住 coverage run，再指储存信号同接收请求嘅客户端。最后睇下面，开函数时先指定用边个 handler。

**对照**　tests/fixtures/lambdas.py · lambda_image 入面嘅 Dockerfile。长指令分行展示，略去镜像摘要同安装依赖。 · tests/fixtures/lambdas.py · booking_functions 用 ImageConfig 指定 src.handler.handle。 · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)

## 第 20 页　删走 Lambda 之前，点拎返记录？

**10:00–10:36**　页内按 3 下　知道 fixture 点解要喺删走容器之前发信号，再将档案拎返本机。

向左嗰支箭嘴，系 pytest 叫 Docker 发 SIGUSR1。头先个启动指令话，一收到就写低行过边几行，唔使等 Lambda 退出。等个档案写完，pytest 经 Docker 复制返电脑，再删除呢条测试用嘅函数。一条测试可以开两个 Lambda，两个容器各有一份记录。最后用 coverage combine 合埋。

**台上**　由右边部电脑开始，跟住信号向左，再跟住档案向右。打开 _collect_coverage 同 booking_functions 嘅 finally，指出即使测试失败都要收记录。

**对照**　tests/fixtures/lambdas.py · lambda_image、_collect_coverage、booking_functions · pyproject.toml · parallel = true · mise.toml · test · demo.py · coverage combine

## 第 21 页　点知系边条测试叫过个 Lambda？

**10:36–11:06**　页内按 2 下　讲得出测试名点样由 pytest 入到 Lambda。

pytest 本身知道跑紧边条测试。request.node.name 连参数名都有，写入前同写入后就分得开。上面呢个 fixture 只做一件事，拎返个名。下面开函数，顺手带埋入去。就算第二个 Lambda 叫另一只名，两个容器都记得系边条测试叫佢。

**台上**　指住 request.node.name，再按一下睇创建函数时点传。调用者打一次 pytest 就得。

**对照**　tests/fixtures/lambdas.py · test_function_name、booking_functions。节录创建时传入嘅测试名。 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 22 页　点样喺报告见返个测试名？

**11:06–11:29**　页内按 3 下　分清量度嘅范围、记录嘅测试名同报告点显示。

先问分母有几大。source 只数 src，branch 连埋判断行咗边一边一齐数。parallel 令每份记录分开储。context 就系上一页带入嘅名。到出报告，show_contexts 会喺行号隔篱畀你点开睇。

**台上**　先指住 src。第二下睇测试名。最后先指住 HTML 设置。

**对照**　pyproject.toml · tool.coverage.run、tool.coverage.html · tests/fixtures/lambdas.py · 容器用 COVERAGE_FILE 指定 /tmp/coverage/.coverage，复制返本机先合并。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 23 页　两次交表，点样认返系同一条测试？

**11:29–11:57**　页内按 3 下　跟住同一个测试名，由两份执行记录追到报告嘅一行。

如果同一个助手识得你，可能净系记得上一句啫。依家特登换另一个 Lambda。第一次写完，pytest 自己查低名单上个编号。用同一份确认再交，第二个容器要攞返完全一样嘅号。你睇住上面嗰行黄标签，两个容器写两份档案，合埋之后都系嗰一条测试。

**台上**　由左至右逐次按，跟住黄色标签。呢次丢低回执，下一节先真系令请求超时。

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · tests/fixtures/lambdas.py · test_function_name、booking_functions · src/booking.py · BookingStore.reserve · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 24 页　边条测试行过「交返原编号」嗰行？

**11:57–12:29**　页内按 2 下　识睇报告嘅红底、1 ctx 同测试名，分得清两份报告。

第一份报告叫 gap。抽起写入后超时、同一份表同时交两次、换 Lambda 再交呢三条，红底话我知第 47 行冇执行。下面系第二份报告，净系跑换容器嗰条。右边 1 ctx 代表有一个测试名，唔系话净系交咗一次。点开佢，就认得上一页个名。完整十四条一齐跑，呢行会见到三个名。

**台上**　指红底，按一下出单跑结果，再按一下解释个名。想重建上面份报告先跑 gap。现场直接去下一页跑 restart。

预演或答问用　`uv run --locked demo.py gap`　[睇输出](demo-output.md#gap)

**对照**　demo.py · gap、restart · output/htmlcov/gap 同 output/htmlcov/restart · src/booking.py 第 47 行。全套报告显示 3 个 context。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 25 页　换个容器重交，编号会唔会变？

**12:29–13:13**　页内按 1 下　对住两个容器编号同两次报名编号，验证重交冇额外扣位。

左边两串短嘅系容器编号，右边长嘅系报名编号。第一行系 pytest 直接查过张表。第二行系换咗容器再交，畀返小林嘅回执。左边唔同，右边一样。最后数清楚，名单得一笔。报告仲会指返啱啱行过第 47 行嘅测试名。

**台上**　跑 restart。等终端印晒，先比左边、再比右边，按一下揭答案。

现场第 3 段，按 Enter　`uv run --locked demo.py restart`　[睇输出](demo-output.md#restart)

**对照**　tests/test_recovery.py · test_fresh_lambda_recovers_booking_after_commit[two-lambdas] · presentation/demo-output.md · restart · output/htmlcov/restart · src/booking.py 第 47 行

---

## 第 26 页　客户话「等极都冇回音。」点用 OpenResty 重现两种超时？

**13:13–13:23**　直接讲，唔使按键　拣得准喺写入之前定之后制造故障。

正常报名同换容器重交都试过。再难少少，如果个程式冇停，只系等唔到回音，点知佢会点做？

**台上**　先问大家收唔到回执，有冇可能已经扣咗位。

## 第 27 页　同样收唔到回执，下一步可以好唔同

**13:23–13:51**　页内按 1 下　分清未写入、已写入同应该停止嘅情况。

名额满咗，当然唔应该派飞。但超时麻烦好多。假如张表未送到，重试要帮小林登记。如果已经写好咗，就要揾返嗰笔。如果两次都冇回音，助手都唔可以讲成功。企喺小林嗰边，单靠等唔到回复，分唔出中间两种。

**台上**　按一下框出中间两行。下一页介绍点样拣超时嘅位置。

**对照**　tests/test_booking.py · test_sold_out_booking_leaves_no_record_or_receipt · tests/test_recovery.py · test_retry_reserves_one_seat、test_two_timeouts_stop_without_a_receipt

## 第 28 页　点样再试一次，先唔会搞乱客户张名单？

**13:51–14:22**　页内按 2 下　分清两条路。助手经过代理交表，pytest 绕过代理独立查表。

上面系写入。OpenResty 系一个用 Nginx 接请求、可以跑 Lua 程式嘅代理。图中只画报名工具交表，问模型嘅请求照常放行。下面绿色呢条系验收。pytest 直接问本机 Floci，唔会畀同一条延迟规则影响。最下面系同一个测试跑两次嘅设置。先睇写入后超时个参数点传。

**台上**　按一下出查表条路。再按一下，框住写入后超时嗰个值。

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat · tests/fixtures/proxy.py · fault_proxy_image、fault_lua、fault_proxy_container · [openresty.org](https://openresty.org/en/)

## 第 29 页　每条测试，点样拣几时超时？

**14:22–14:58**　页内按 3 下　知道由 pytest 拣故障点，唔使喺报名程式加一个测试开关。

上一页同一条测试有两个值。今次用写入后超时。pytest 将拣好嘅值写入自己嗰份 Lua，档案已经挂入代理容器。重开代理，等健康检查过咗先交表。下面系 Nginx 配置，请求入嚟先行呢段 Lua。规则只拦第一次写入，问模型同重试照过。

**台上**　先指住写入 fault.lua，再睇重开同等服务。最后指住 Nginx 入面边句叫 Lua。打开 tests/test_recovery.py 睇埋完整条件。

**对照**　tests/test_recovery.py · fault_lua.write_text、restart 同 HttpWaitStrategy。节录，下一页展开 Lua。 · tests/fixtures/proxy.py · fault_proxy_image 嘅 nginx.conf、fault_lua 同 fault_proxy_container

## 第 30 页　情况一　未写入就超时

**14:58–15:34**　页内按 3 下　知道第一次未写入时，重试先系真正登记嗰次。

Lua 先拣中写名单嘅请求，问模型唔会入到嚟。第一次会记低已经拦过，等四秒就结束。工具等到第二秒已经报超时。SDK 自己冇重试，系助手再叫工具。第二份表会放行，先至真系扣咗一个位。

**台上**　先框 injected，再框超时前退出，最后睇重试。timeouts 可以喺预演一次过试齐两个位置。下一页即场跑错版。

预演或答问用　`uv run --locked demo.py timeouts`　[睇输出](demo-output.md#timeouts)

**对照**　tests/test_recovery.py · timeout-before-commit。节录 Lua，略去读取请求头、日志同成功后延迟嘅处理。 · src/handler.py · read_timeout=2 · tests/fixtures/lambdas.py · AWS_MAX_ATTEMPTS = 1

## 第 31 页　情况二　写完名单先超时

**15:34–16:21**　页内按 3 下　见到同一份确认多扣一个位，明白点解要单独测写入后超时。

呢次先交表。Floci 话写入成功，OpenResty 记低个号，先等四秒。助手只知自己等唔到，再叫工具交一次。我喺副本改错一行，令程式将第二次当新申请。估吓净返几个位？如果净返两个，扣多一次，排紧队嗰位就冇得入。

**台上**　先指住写入同 200，再揭超时。即场跑 bug，等大家睇到 assert 8 == 9 先按最后一下。

现场第 4 段，按 Enter　`uv run --locked demo.py bug`　[睇输出](demo-output.md#bug)

**对照**　tests/test_recovery.py · 节录写入后超时一段，略去记录首次写入编号嘅日志。 · demo.py · bug 喺副本将 self.confirmation_id 换成 call_id。 · presentation/demo-output.md · bug

---

## 第 32 页　点样证明重试成功，又冇扣多一个位？

**16:21–16:31**　直接讲，唔使按键　知道重试之后应该独立验收边啲结果。

有个好简单嘅办法，直头唔畀佢试第二次，咪唔会多扣啰。但如果第一次都未写入，小林点算？我哋要佢可以重试，仲要保住原本嗰张飞。

**台上**　请台下讲出点样先算补救成功。

## 第 33 页　重试时，点认得系同一份报名？

**16:31–17:17**　页内按 2 下　分清调用号同确认号，再数位、查名单、对原回执。

好似打两次电话报名，两通电话有两个通话编号，但你得一份申请。上面个错版用咗通话编号认人，即系每次工具调用嘅编号。等到超时，工具话未知结果，模型再叫一次，个号就变咗，程式当咗新申请。下面改用小林原本嗰个确认号，资料库见到已经有呢单，就读返旧记录。点知真系同一张飞？首次写入成功，OpenResty 会记低个回执号。重试之后用佢、名单同小林张飞一齐对。

**台上**　按一下框出每次都会变嘅调用号。再按一下框出唔变嘅确认号，最后指住底下验收标准。

**对照**　src/agent.py · BookingAgent.reserve，上面系 demo.py 生成嘅错版，下面系仓库本身嘅写法。 · src/booking.py · BookingStore.reserve · tests/test_recovery.py · test_retry_reserves_one_seat、首次写入嘅编号

## 第 34 页　用返同一条测试，再试写入后超时

**17:17–18:00**　页内按 1 下　见到改完代码点样用一条指令再验同一个故障，唔使人手制造超时。

仲记唔记得开头话，AI 改五版，你就要验五次？头先嗰条测试同超时位置都冇改。我按一下，佢自己交表、整迟个回执，再交、再查。睇吓头次写入同小林收到嗰个号，系咪一样？张名单一笔，仲有九个位。两版都叫咗工具两次，错版剩八个，呢版剩九个。呢啲先系我次次都想验嘅嘢。

**台上**　先指住今次终端嘅实跑时间，再对同一轮嘅编号。按一下揭结果。计时唔包下载模型同首次建镜像。

现场第 5 段，按 Enter　`uv run --locked demo.py fix`　[睇输出](demo-output.md#fix)

**对照**　tests/test_recovery.py · test_retry_reserves_one_seat[timeout-after-commit] · presentation/demo-output.md · bug、fix

## 第 35 页　14 个测试，覆盖咗几多报名代码？

**18:00–18:30**　页内按 1 下　识得解释 100% 嘅范围同分母。

呢度嘅一百巴仙只计我哋自己个 Python 报名应用。一百零一条可执行语句，同八个分支结果都行过。模型本身、Floci、Lua 同测试工具都唔喺分母入面。

**台上**　先讲左边两个分母，喺右边揾到 Total，再按一下讲清楚范围。呢个系预演嘅完整报告。

预演或答问用　`uv run --locked demo.py report`　[睇输出](demo-output.md#report)

**对照**　pyproject.toml · source = ["src"] · demo.py · report · output/htmlcov/report/index.html · 14 个测试，其中 13 个用 Lambda

---

## 第 36 页　有咗 100% 覆盖率，FDE 点决定呢版交唔交得？

**18:30–18:40**　直接讲，唔使按键　知道今次结果证明到咩，仲要补咩证据。

本机十四个测试都过晒。假如你系主办方，听日要真系开畀几千人用，呢份成绩表够唔够？

**台上**　等一等。请台下讲一件本机仲未试嘅事。

## 第 37 页　客户问「听日开畀几千人用，得唔得？」

**18:40–19:16**　页内按 1 下　区分本机证据同真实环境先至验到嘅事。

今日 Qwen 跟呢句粤语做过一次，唔代表换晒问法同模型都会一样。Floci 验到写入效果，真实 AWS 嘅权限同网络仲要另试。AI 如果加咗一条唔需要嘅入口，或者多叫十次服务，名单都可以完全正确。客户话几千个人一齐用，仲要试埋繁忙时段几耐收到飞。今日呢份本机报告答唔到呢句。

**台上**　两行各讲一个正式环境嘅检查。按一下再加成本同攻击面。

**对照**　tests/test_model.py · test_model_requests_tool_without_writing · tests/test_recovery.py · test_retry_reserves_one_seat · 今次只用本机模型同本机 AWS 接口，冇做正式环境测试。

## 第 38 页　仲有 9 个位，点解小林入唔到场？

**19:16–20:54**　页内按 2 下　识得用覆盖率查漏，用测试名追踪，再靠断言验收实际效果。

我依家将读返旧回执嗰行，改成派一个新号。等紧测试嗰阵，顺住呢三行睇。第一，行过晒未？第二，边条测试行过？第三，小林手上张飞，门口张名单认唔认得？两份覆盖率报告都系一百分，错版有三个测试捉到个错。开场个电话可以点答？唔好帮小林开张新单。请前台先按原本份申请对名单，核对身份，揾到先补返原本张飞。揾唔到就交畀负责人查，唔好凭手机一句成功就派。呢个版本唔交。我只要谂清楚点先算派啱飞，写低一次。AI 再改，重跑就会帮我对返，唔使次次靠我记得查。

**台上**　即场跑 wrong。等紧嗰阵逐行解释。对终端最后两个编号。按一下出两份结果，再按一下答返门口嗰句。三条失败系写入后超时、同时交同一份申请、换容器重交。

现场第 6 段，按 Enter　`uv run --locked demo.py wrong`　[睇输出](demo-output.md#wrong)

**对照**　demo.py · wrong_receipt、variant · presentation/demo-output.md · report、wrong · booking.py · 原本 return original_id，错版将 original_id 改成 booking_id。

---

## 第 39 页　两个 Agent 一齐交表，点样测会唔会扣多咗？

**20:54–21:04**　直接讲，唔使按键　将原本嘅黑箱测试用喺两个 Lambda 一齐报名。

香港站个 Bonus 系同一张订单换一种执行方法。今次我将一前一后嘅两次交表，改为两个助手一齐交，睇吓门口验飞嗰套方法仲用唔用得。

**台上**　时间唔够，可以由第 38 页直接跳到第 47 页。

## 第 40 页　两个请求，究竟系几多份报名？

**21:04–21:27**　页内按 1 下　先分清同一单重交同两个人争位，先可以定预期。

第一行，小林部手机同电脑交咗同一份确认，原本十个位。第二行，小林同阿陈各自确认，今次得返最后一个位。两种情况我都会见到两次请求，但张飞应该点派？

**台上**　先讲上面，再按一下显示下面，畀大家估两边会点。

**对照**　tests/test_concurrency.py · test_two_lambdas_submit_the_same_confirmation、test_two_people_compete_for_last_seat

## 第 41 页　两边各自跑，点样先会争到同一个位？

**21:27–21:52**　页内按 1 下　睇得出两个独立容器共享嘅资源系乜。

如果每个助手有自己张表，各自都会以为仲有位。所以今次同一条测试入面开两个 Lambda，畀佢哋同一个表名。开另一条测试先用新表。测试完之后，仍然系 pytest 直接查表。

**台上**　指住两条线汇合嘅地方。按一下先出查表嗰条线。

**对照**　tests/test_concurrency.py · test_two_people_compete_for_last_seat · tests/fixtures/lambdas.py · booking_functions

## 第 42 页　pytest 点样一齐交两份申请？

**21:52–22:20**　页内按 3 下　整两次并发请求，沿用同一个公开入口。

开两个工作线程就可以各自调用一个 Lambda。submit 两次先至攞结果，程式有机会同时进行。呢度用小林同阿陈两个唔同确认号。我哋唔保证数据库一毫秒都唔差咁收到两份，只验最后有冇超卖。

**台上**　先讲参数，再指两份确认，最后一齐睇两个结果。

**对照**　tests/test_concurrency.py · test_two_people_compete_for_last_seat。略去两份申请嘅内容，调整长行折行。

## 第 43 页　点样保证登记同扣位一齐成功？

**22:20–22:47**　页内按 2 下　明白写入条件点样限制重复报名同超卖。

登记同扣位放入同一次 TransactWriteItems。喺 Python 先查到仲有位，唔保证写入嗰下仲有。登记嗰阵，呢个确认号要未用过。扣位嗰阵，剩低至少一个位先得。我将两样放入同一宗交易，任何一样唔得，就两样都唔做。

**台上**　按一下解释认单，第二下解释余位，唔使观众背语法。

**对照**　src/booking.py · BookingStore.reserve、transact_write_items，两个 ConditionExpression 节录。略去表名、写入项目、扣减表达式同常数 :one = 1。

## 第 44 页　第二次写唔到，应该派飞定拒绝？

**22:47–23:07**　页内按 1 下　同样写唔入，按查到嘅记录决定交返旧飞定拒绝。

资料库唔接受第二次写入，唔代表小林一定报唔到。如果查到同一个确认号已经有张飞，照畀返佢，唔再扣。相反，两个人争一位，迟咗嗰个揾唔到自己份申请，就唔可以攞咗人哋张飞。

**台上**　先行上面，再按一下出下面。同一个确认号先可以攞原本张飞。

**对照**　src/booking.py · TransactionCanceledException 后用 ConsistentRead 查返同一份确认。

## 第 45 页　点验收两个 Lambda 嘅结果？

**23:07–23:30**　页内按 1 下　可以自己写出两个并发情况嘅验收要求。

同一份确认重交，小林两边都要攞到同一个号，名单得一笔。得返一个位，两个人申请，边个先到都得，但只可以一个成功。睇埋名单，个号要属于成功嗰位。

**台上**　按一下框出相同嘅报名笔数。再问观众，净系数到一笔够唔够？

**对照**　tests/test_concurrency.py · 两条并发测试都用 dynamodb_client.scan 核对编号、笔数同余位。

## 第 46 页　两个助手一齐报名

**23:30–24:18**　页内按 1 下　现场用两个 Lambda 容器验证并发时嘅业务结果。

我唔估计边个助手行得快，亦唔写死小林一定赢。第一个测试只要求一个人成功，一个人被拒，唔可以有负数位。第二个测试就要见到同一个编号。两条都系由同一个入口报名，再独立查表。

**台上**　切去终端。先指住 1 人被拒，再指住同一个编号，返嚟按一下。

现场第 7 段，按 Enter　`uv run --locked demo.py race`　[睇输出](demo-output.md#race)

**对照**　presentation/demo-output.md · race · tests/test_concurrency.py · test_two_people_compete_for_last_seat、test_two_lambdas_submit_the_same_confirmation

## 第 47 页　Q&A

**24:18–24:30**　直接讲，唔使按键　听众将同一套方法用返喺自己嘅工作。

你返到公司，揾一样做两次就会出事嘅嘢。譬如派优惠券，按完等唔到，用户再按多次。你会查边张表，点知冇派多咗？就算个程式入面冇 Agent，只系用 AI 写代码，一样可以由入口试到结果。

**台上**　先等观众畀一个例子。下页系代码同练习，可以留喺画面答问。

## 第 48 页　下次 AI 改完代码，点知旧问题冇返嚟？

**24:30–25:00**　直接讲，唔使按键　带走一个做法，先将自己次次都要亲手验嘅一件事写成测试。

AI 改五版，五版都要验。分别系，唔使你亲手报五次名。今次我改咗内部方法名，一行测试都冇改，十四个测试全部通过。你听日返去，拣一样次次都要自己验嘅嘢，由用户入口试到最后个结果。多谢大家。

**台上**　预演用 refactor，打开对应嘅 GitHub 仓库要有权限。最后请大家将人手验收步骤写成测试。

预演或答问用　`uv run --locked demo.py refactor`　[睇输出](demo-output.md#refactor)

**对照**　[github.com](https://github.com/alex-au-922/agent-e2e-testing-with-pytest) · README.md · 安装同准备步骤 · demo.py · refactor · presentation/demo-output.md · refactor
