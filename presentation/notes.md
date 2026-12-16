# 用 AI 写代码，还是要测端到端

[PowerPoint](agent-e2e-guangzhou.pptx) · [台上提示](../PRESENTER.md) · [本机预演](demo-output.md)

48 页全部放映。讲解连示范预 25 分钟，另留 5 分钟答问。时间由封面开始计，系编排预算。页内按键只计分步显示，翻页要再按一下。每段现场示范喺终端按一次 Enter，唔计入投影片嘅按键。

## 第 01 页　用 AI 写代码，还是要测端到端

**00:00–00:15**　直接讲，唔使按键　听到 AI 改得愈快，自己要验嘅版本就愈多。

大家好，我系 Alex。AI 一日帮你改五版，听落好快。五版都要你自己验呢？假设你今日要交一套报名系统，开场前收到呢个电话。

**台上**　讲到「自己验」停一停，再带入假设嘅客户现场。

**对照**　AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

## 第 02 页　仲有十分钟开场，门口验唔到张飞

**00:15–00:44**　页内按 1 下　明白今次你由倾需求跟到开场，客户有问题就揾你。

我喺香港 Python User Group。上次喺香港我哋验库存，今日验飞。假设你系 FDE，即系落到客户现场，负责交付嘅工程师。呢套报名系统由倾需求到验收都系你一脚踢。仲有十分钟开场，主办方打嚟话，小林手机有张飞，名单就揾唔到个号。后面仲排紧队，佢问你呢句。

**台上**　按一下先出客户嗰句。等观众拣，再问「如果头先已经扣咗位呢？」

**对照**　假设嘅验收场景。应用测试回执同名单编号，冇模拟现场闸机。 · demo.py · wrong、bug · Testing Python Workflows with Floci，香港站第 7 页

---

## 第 03 页　FDE 一脚踢，点样喺本机快手验收？100% 覆盖率够唔够交货？

**00:44–00:56**　直接讲，唔使按键　知道点解值得将重复嘅验收工作写成测试。

先查小林份申请，唔好开多一单。你一个人由写到验，点先可以每次改完都试到呢一步？睇覆盖率又够唔够？

**台上**　先答返门口，再倒返去交付之前。下页请大家数吓每次改版要做几多嘢。

## 第 04 页　AI 一日改五版，你要手动验五次？

**00:56–01:35**　页内按 2 下　知道写一次端到端测试，可以省返每次改版都要人手做嘅几步。

假设你一个人跟晒。AI 改好一版，你就要放低手头嘅嘢，自己报一次名、查名单、数位、对编号。改得愈快，你就愈忙。仲有一样，张表已经交咗，偏偏个回执迟咗。你想试吓再交会唔会扣多个位，靠人手点撞得返？我将呢几步写成一条端到端测试。下次喺本机跑一条指令，由报名入口验到名单，唔使次次部署，亦唔使郁客户啲资料。

**台上**　先问每改一版边个验。按一下出最难重现嘅超时，再按一下出 pytest。讲明系帮你自动验结果嘅工具，预演时间见第 34 页。

**对照**　假设一日改五版。第 31、34 页用同一条测试对照改动前后。 · tests/test_booking.py · book、persisted_state、test_retry_reserves_one_seat · presentation/demo-output.md · fix

## 第 05 页　代码覆盖率要几高先够？

**01:35–02:03**　页内按 2 下　识得追问派飞嗰行执行过之后，究竟派啱未。

一条测试好快就跑完，但我点知仲有边度未试？九成九听落好多，漏咗嗰行啱啱系超时之后派飞呢？覆盖率帮我哋揾漏测。就算派飞嗰行行过，我仲要睇小林收到嗰张飞啱唔啱。咁点样决定要验啲乜？

**台上**　问大家边一行可以唔试。第一下出 100%，第二下出门口嗰条问题。

**对照**　pyproject.toml · tool.coverage.run · demo.py · report、wrong

---

## 第 06 页　点解要做黑箱测试？换转系你报名，你会点试？

**02:03–02:11**　直接讲，唔使按键　识得企喺用家嗰边，讲出自己会点试，先至写测试。

写完代码，收埋个编辑器。换转你系小林，自己亲手试报名，你会点知报到名？

**台上**　畀观众讲出会睇张飞，再问门口凭乜畀你入。

## 第 07 页　人手点试，写测试就照住嗰几步

**02:11–02:45**　页内按 2 下　睇到人手验收同自动测试逐步对应，认得边个动作同边个结果要验。

我写完代码，自己用一次，会点试？扮小林交表，睇吓收到边张飞。再企喺主办方嗰边，查张名单，数吓剩几个位，对返飞上面个号。呢几步你未睇过一行代码都讲得出。呢个就系黑箱测试嘅出发点。将嗰几步交畀 pytest 做，入面换咗个写法，只要报名方法同结果冇变，呢条测试就用得返。

**台上**　先净系睇上面，由左读到右。按一下出下面条路，逐栏对住讲。请台下讲出要见到几多笔、几个位，再按一下对答案。

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat、book、persisted_state。测试经 Lambda 接口交表，直接查本机名单，冇操作手机画面或闸机。

## 第 08 页　Strands Agent 收到报名，边个负责扣位？

**02:45–03:27**　页内按 3 下　认得模型、执行工具嘅助手同储存报名嘅地方。

我哋未睇系统入面点写，已经知道要验乜。依家先睇下条请求点行。小林按确认，系统畀份申请一个确认号。中间系报名 Lambda，收到请求就开工。入面个机械人系 Strands Agent，佢问模型，模型可以要求用报名工具。Strands 叫 Python 工具执行，工具先至会落笔。DynamoDB 储住名单同余位。最后工具攞到个号，程式就交返畀小林。

**台上**　第一下出模型嘅要求，名单仲未变。再按一下追到工具写入。最后对回执同名单。

**对照**　agent_testing_demo/handler.py · handle · agent_testing_demo/booking.py · book、reserve、BookingStore.reserve

---

## 第 09 页　点样用 Floci 喺本机跑 Lambda，由报名入口一路验到名单？

**03:27–03:37**　直接讲，唔使按键　讲得出点解要连埋 Lambda 同张名单一齐测。

黑箱帮我哋定咗要验嘅结果。点样由交表试到出飞，连埋张名单一齐验？我喺本机用 Floci 开返呢个报名 Lambda。

**台上**　下一页指住报名、问模型、写名单三个接口。

## 第 10 页　Floci 喺本机模拟三个 AWS 接口

**03:37–04:12**　页内按 2 下　跟到请求由 pytest 入 Lambda，点样问模型、写名单，再由测试独立查表。

谂返人手试嗰两边。左边嘅 pytest 扮小林，经 Lambda 嘅 Invoke 接口交表。Floci 喺 Docker 开一个容器，里面跑 Strands Agent。上面条线经 Bedrock 问本机 Qwen，下面条线由报名工具写 DynamoDB。最后条绿线就系主办方查名单。今次 pytest 直接读测试表，独立核对个号。

**台上**　先指交表入口，再按一下出问模型同写名单。最后一下指返绿色条线，主办方查名单先用呢条路，小林唔会直接查数据库。

**对照**　agent_testing_demo/handler.py · handle · tests/local_stack.py · endpoint、Deployment.deploy · tests/test_booking.py · invoke、persisted_state · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · Qwen 图标 © 2023 LobeHub，MIT 许可见 presentation/NOTICE.md

## 第 11 页　人手试一次报名，点写成 pytest 测试？

**04:12–05:07**　页内按 3 下　将人手试嘅动作同核对嘅结果，一步步对到测试代码。

睇返上面三步。第一，扮小林报名，book 经 Lambda 交表，攞返张飞。第二，扮主办方，直接睇测试名单。第三，余位应该系九个，成张名单应该净系得小林收到嗰个号。呢度由报名接口开始，冇模拟手机按掣。由用家角度决定验乜，呢个系黑箱。由报名入口试到名单同回执，呢段就系今次端到端嘅范围。pytest 帮我自动再做。小林唔会因为我改咗个函数名就唔识报名，呢条测试亦唔使跟住改。

**台上**　每按一下指住一个红框。对返第 7 页人手试嗰条路，交表攞飞、查名单、核对编号。跑 book，指住终端两个相同嘅号。

现场第 1 段，按 Enter　`uv run --locked demo.py book`　[睇输出](demo-output.md#book)

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat、book、persisted_state。略去类型同打印结果。 · presentation/demo-output.md · book

---

## 第 12 页　Floci、OpenResty 同 coverage.py 喺本机测试各自做啲乜？

**05:07–05:17**　直接讲，唔使按键　由要解决嘅问题拣工具。

有咗第一条验收测试，跟住要搞掂三件事。点样本机跑？点样每次都试到超时？仲有，点知测试有冇行到嗰行代码？

**台上**　三个名读一次就够。下一页由左至右讲。

## 第 13 页　要试啲乜？边件工具帮到手？

**05:17–05:55**　页内按 2 下　由测试需要揾到对应工具，再讲得出睇咩结果。

想用原本嘅 AWS 接口，就叫 Floci 喺本机接。想睇报名成功但收唔到回音，就喺中间加 OpenResty，用 Lua 拖住个回复。想知边条测试行过嗰行，coverage.py 记低行号同测试名。三行都由 pytest 安排。

**台上**　先读第一行。每按一下多一行，讲埋嗰行最右边见到咩。

**对照**　tests/local_stack.py · endpoint、fault_proxy、Deployment.deploy · tests/openresty/booking_fault.lua · demo.py · report

## 第 14 页　pytest 点样喺本机开齐服务？

**05:55–06:33**　页内按 3 下　分得清边个开模型服务、边个开报名程式，同埋点解每次都由十个位开始。

pytest 嘅 fixture 负责准备同收尾。第一次先下载大约 1.83 GB 嘅模型，同埋 build 报名镜像。开测试嗰阵，pytest 开本机模型同 Floci，将佢哋放喺同一个 Docker 网络。Floci 要经 Docker socket 先开到 Lambda，只喺可信嘅本机环境咁做。每条测试用新表，所以头先扣咗嘅位唔会带落下一条。

**台上**　第一下留意模型服务，第二下睇 Floci。第三下交出 pytest 用嘅本机地址。

**对照**　tests/local_stack.py · endpoint、table、inference。节录代理模式，略去类型同设置，地址分两行展示。 · tests/local_model.py · 模型缓存同 SHA-256 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 15 页　Lambda 点样经 Floci 问本机模型？

**06:33–07:06**　页内按 2 下　揾到 Lambda 用紧边个模型、请求去边，同埋冇模型要求用工具会点。

Lambda 容器里面嘅 Python 用 BedrockModel。model_id 话畀你知问边个模型。喺 Docker 网络入面，地址 floci 指去模拟服务。佢将对话转畀真正跑 Qwen 嘅 llama.cpp。下面嘅对照用 Floci 2.3.0 默认固定文字回复，冇工具请求，程式就交唔到表。

**台上**　先指模型名。再指地址，强调容器入面用 floci，主机用上一页嘅地址。下面嘅 words 留畀问答。

预演或答问用　`uv run --locked demo.py words`　[睇输出](demo-output.md#words)

**对照**　agent_testing_demo/handler.py · handle、BedrockModel，节录参数 · tests/local_stack.py · endpoint 选择 Bedrock 代理 · tests/test_booking.py · test_text_only_reply_cannot_complete_booking · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · [github.com](https://github.com/ggml-org/llama.cpp)

## 第 16 页　Strands 点样叫报名工具做嘢？

**07:06–07:42**　页内按 3 下　知道要求用工具同真系执行工具有咩分别。

程式用 BOOKING_INSTRUCTIONS 交代，只处理确认咗嘅报名，第一次结果未明先再试一次。我交畀 Strands 嘅工具只得 reserve，即系留一个位。模型可以提出用佢，Strands 负责执行。reserve 攞住已经确认嘅申请去写名单。张飞嘅编号由工具直接交返畀程式，唔叫模型抄多次。做故障测试嘅时候，工具嘅请求会先经过 OpenResty。

**台上**　第一下框出唯一嘅工具。第二下指住真正写入位置。再按一下，收好编号，唔使模型再抄。

**对照**　agent_testing_demo/booking.py · book、内部工具 reserve 同 BookingStore.reserve。节录正常路径，略去错误处理同 hooks。 · [github.com](https://github.com/strands-agents/sdk-python)

## 第 17 页　净系问 Qwen，佢识唔识分几时要交表？

**07:42–08:28**　页内按 1 下　亲眼分清工具请求同实际写入。

我经 Floci 直接问本机 Qwen 两句。第一句「我确认报名，帮我留一个位。」佢要求用 reserve。第二句「我净系问吓，唔报名。」佢净系回文字。今次冇交畀 Strands 执行，所以两次都冇落笔。第十一页由报名入口跑，就真系多一笔。

**台上**　切去终端。指住 toolUse 同最尾嘅 0 笔，返嚟按一下。换问法可能会有唔同选择。

现场第 2 段，按 Enter　`uv run --locked demo.py model`　[睇输出](demo-output.md#model)

**对照**　tests/test_booking.py · test_model_requests_tool_without_writing · presentation/demo-output.md · model、book

## 第 18 页　净系量度 pytest，点知 Lambda 行过边几行？

**08:28–09:05**　页内按 2 下　指出边度先量度到报名代码，分清本机测试同 Lambda 嘅工作。

你喺出面见到报名成功，睇唔到入面行过边一行。我想知重交同一份表嗰阵，有冇行过攞返旧编号嗰段。pytest 自己系一个 Python 程式。经 Floci 调用 Lambda，执行报名嗰个 Python 喺 Docker 入面，所以 coverage.py 都要喺嗰度开。

**台上**　先指住左边嘅测试。按一下出容器，第二下指住容器里面嘅 coverage.py。

**对照**　tests/test_booking.py · invoke · tests/local_stack.py · Deployment.deploy · Dockerfile · ENTRYPOINT · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html)

## 第 19 页　点样用 coverage.py 包住 Lambda？

**09:05–09:41**　页内按 3 下　分得出追踪代码嘅 coverage.py、接收请求嘅 runtime 同真正做报名嘅入口。

睇 Dockerfile 最尾嗰两句。ENTRYPOINT 系容器一开就行嘅指令。先开 coverage run，跟住由佢启动 awslambdaric，即系负责接请求嘅 Lambda 客户端。收到事件之后，佢先会交畀最下面嘅 handle 报名。中间个 USR1 我下一页会用。

**台上**　第一下睇 coverage run，第二下睇佢包住边个，第三下先落到报名入口。

**对照**　Dockerfile · ENTRYPOINT 同 CMD。省略安装步骤，长指令分行展示。 · agent_testing_demo/handler.py · handle · [docs.aws.amazon.com](https://docs.aws.amazon.com/lambda/latest/dg/python-image.html) · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)

## 第 20 页　拆走 Lambda 之前，点拎返记录？

**09:41–10:13**　页内按 3 下　讲得出点样将容器里面嘅记录带出嚟，变成一份报告。

测试做完，Lambda 仲等紧下一单。pytest 喺清理之前送一个叫 SIGUSR1 嘅信号畀 coverage.py，即系叫佢而家储存。等佢写好，pytest 先复制返本机，最后先删 Lambda。parallel 开咗，每个容器各自留一个档案。去到本机，combine 将几份记录合成一份。

**台上**　第一下出储存，第二下出复制同清理，第三下睇本机点样合并。

**对照**　tests/lambda_image.py · collect_coverage，节录发送信号同复制步骤 · tests/local_stack.py · Deployment.deploy 先收集再 delete_function · pyproject.toml · parallel = true · demo.py · report

## 第 21 页　Lambda 点知系边条测试叫佢？

**10:13–10:44**　页内按 3 下　揾到测试名嘅来源，知佢点样跟住 Lambda。

每次 pytest 跑测试，request.node.nodeid 就系条测试嘅全名，连埋参数都分得开。准备张表嗰阵记低个名，开 Lambda 嗰阵再交入去。同一条测试开两个新容器，都会收到同一个名。台上唔使手动设任何开关。

**台上**　第一下指住测试名。第二下讲用边个 Docker 镜像，第三下睇个名点样交畀 Lambda。

**对照**　tests/local_stack.py · table、Deployment.deploy，节录传递测试名嘅设置，略去表名同数据库地址。 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 22 页　点样喺报告见返个测试名？

**10:44–11:11**　页内按 2 下　分得清几时记录测试名，几时喺报告显示佢。

上一页 pytest 带入嚟嘅名，coverage.py 会由呢度读。个名同执行记录一齐写入容器嘅档案。source 设定净系量度自己个报名应用，branch 连埋判断嘅去向一齐数。合并完再出 HTML 报告，就可以逐行揾返个名。

**台上**　先睇 context 嗰行，第二下先出生成报告嘅指令。

**对照**　pyproject.toml · tool.coverage.run · demo.py · report，省略输出目录参数。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 23 页　换个 Lambda，仲拎唔拎得返原本张飞？

**11:11–11:40**　页内按 2 下　识得用张名单做对照，知道应该睇报告边一行。

模拟小林报名之后冇保留到张飞。第一次收到回复，测试唔读个编号就丢低佢，删埋第一个 Lambda。pytest 自己查表，抄低原本个编号。第二个容器完全冇上次嘅记忆，佢要由名单揾返旧编号。测呢件事嗰条叫 fresh lambda。记住第 63 行，一阵开报告睇。

**台上**　指住同一份确认、两次调用。按一下出直接查表，再按一下睇新容器点样攞返原编号。

**对照**　tests/test_booking.py · test_fresh_lambda_recovers_booking_after_commit · agent_testing_demo/booking.py · 60–63 行，略去错误文字。 · 第一次收到成功响应后关闭 Payload。呢个模拟回执冇保留，另外用 OpenResty 实测超时。

## 第 24 页　边条测试行过「交返原编号」嗰行？

**11:40–12:16**　页内按 2 下　睇识报告入面嘅红底、1 ctx 同测试名，分得清两份报告。

上面份报告叫 gap。抽起写入后超时、同一份表同时交两次、换 Lambda 再交呢三条，红底话我知第 63 行冇执行。下面系另一份报告，净系跑换容器嗰条。右边嘅 1 ctx 系一个测试名。点开佢，就认得 fresh lambda。完整十四条一齐跑，呢行会见到三个名。

**台上**　指住红底。第一下出单跑结果，再按一下揭开测试名。呢两行来自唔同嘅报告，唔好讲成全套只有一条测试行过。

预演或答问用　`uv run --locked demo.py gap`　[睇输出](demo-output.md#gap)

**对照**　demo.py · gap、restart · htmlcov/gap 同 htmlcov/restart · booking.py 第 63 行。全套报告显示 3 个 context。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 25 页　换个容器重交，编号会唔会变？

**12:16–13:04**　页内按 1 下　对住两个容器编号同两次报名编号，验证重交冇额外扣位。

第一行系旧容器，右边个编号由 pytest 自己查出来。第二行系新容器，右边系畀返小林嘅回执。你睇左边，两串容器编号唔同，但右边两串报名编号系一样嘅。最后数清楚，名单得一笔。报告仲会指返啱啱行过第 63 行嘅测试名。

**台上**　今次跑 restart。等终端印晒，先比左边、再比右边，按一下揭答案。

现场第 3 段，按 Enter　`uv run --locked demo.py restart`　[睇输出](demo-output.md#restart)

**对照**　tests/test_booking.py · test_fresh_lambda_recovers_booking_after_commit · presentation/demo-output.md · restart · htmlcov/restart · booking.py 第 63 行

---

## 第 26 页　客户话「等极都冇回音。」点用 OpenResty 重现两种超时？

**13:04–13:15**　直接讲，唔使按键　拣得准喺写入之前定之后制造故障。

正常报名同换容器重交都试过。再难少少，如果个程式冇停，只系等唔到回音，点知佢会点做？

**台上**　先问大家收唔到回执，有冇可能已经扣咗位。

## 第 27 页　同样收唔到回执，下一步可以好唔同

**13:15–13:49**　页内按 1 下　分清未写入、已写入同应该停止嘅情况。

名额满咗，当然唔应该派飞。但超时麻烦好多。假如张表未送到，重试要帮小林登记。如果已经写好咗，就要揾返嗰笔。如果两次都冇回音，助手都唔可以讲成功。企喺小林嗰边，单靠等唔到回复，分唔出中间两种。

**台上**　按一下框出中间两行。下一页介绍点样拣超时嘅位置。

**对照**　tests/test_booking.py · test_sold_out_booking_leaves_no_record_or_receipt、test_retry_reserves_one_seat、test_two_timeouts_stop_without_a_receipt

## 第 28 页　点样再试一次，先唔会搞乱客户张名单？

**13:49–14:29**　页内按 2 下　分清两条路。助手经过代理交表，pytest 绕过代理独立查表。

上面系写入。OpenResty 系一个用 Nginx 接请求、可以跑 Lua 程式嘅代理。图中只画报名工具交表，问模型嘅请求照常放行。下面绿色呢条系验收。pytest 直接问本机 Floci，唔会畀同一条延迟规则影响。最下面系同一个测试跑两次嘅设置。先睇写入后超时个参数点传。

**台上**　按一下出查表条路。再按一下，框住写入后超时嗰个值。

**对照**　tests/test_booking.py · test_retry_reserves_one_seat、persisted_state · tests/local_stack.py · fault_proxy · tests/openresty/nginx.conf · tests/openresty/booking_fault.lua · [openresty.org](https://openresty.org/en/)

## 第 29 页　pytest 拣嘅超时位置，点传畀 OpenResty？

**14:29–15:13**　页内按 3 下　跟住同一个值，由 pytest 写入设置档，睇到 OpenResty 点拣中写入后超时。

今次要重现嘅系，张表收咗但冇回音。Floci 写完，代理等四秒，工具只等两秒，所以工具话超时。第一步，头先框住嘅参数去到 request.param。pytest 写一个细档，入面得一行 return "timeout-after-commit"，跟住将佢挂入代理容器。第二步，报名工具一发请求去代理，Nginx 配置会先叫 booking_fault 呢段 Lua，正常先继续转发。第三步，Lua 读返个值。呢个模式只会拖住第一次写名单嘅回复。重试照常转交。改测试参数就可以换个位置，报名程式唔使郁。

**台上**　开页只见到 pytest。每按一次，跟一个红框。先由参数写成档，第二下加埋 Nginx 点叫 Lua，最后出 Lua 读返同一个值。下一页先睇另一种，未写入就超时。

**对照**　tests/local_stack.py · fault_proxy 写 settings 档再挂入 /faults/fault_mode.lua，略去代理嘅网络名。 · tests/openresty/nginx.conf · location / · tests/openresty/booking_fault.lua · 1、11 行。略去只拦第一次报名写入嘅条件。

## 第 30 页　情况一　未写入就超时

**15:13–15:46**　页内按 2 下　第一次未写入时，重试要真正登记。分得出边个叫工具再交表。

第一种情况，申请根本未交畀 Floci。工具等两秒都等唔到，就报超时。下面个设置关咗 AWS SDK 自己嘅重试，所以第二次系助手再叫工具。今次代理放行，先至真正用咗一个位。呢个做法听落好合理，但假如第一下已经写咗呢？

**台上**　一按出超时，第二下出重试。指住代码讲工具只试一次。下页先现场跑。

预演或答问用　`uv run --locked demo.py timeouts`　[睇输出](demo-output.md#timeouts)

**对照**　tests/openresty/booking_fault.lua · timeout-before-commit，先等 4 秒，冇转交第一次写入。 · agent_testing_demo/handler.py · read_timeout=2、total_max_attempts=1 · tests/test_booking.py · test_retry_reserves_one_seat

## 第 31 页　情况二　写完名单先超时

**15:46–16:39**　页内按 3 下　见到第一次已经扣位。错版将重试当新报名，令另一个人冇咗个位。

睇返头先嘅 timeout-after-commit。Lua 先将写入交畀 Floci，确认写入成功先拖住回复四秒。工具只等两秒，所以助手唔知得唔得，再交一次。我喺副本改错一行，令程式当第二次交表系新报名。大家估吓剩几个位？假设得返两个位，咁样扣多一个，下一个排队嘅人本来有位，依家无端端变咗满额。

**台上**　第一下出写入成功，第二下出超时再交。跑 bug，指住 assert 8 == 9。第三下揭晓点解。

现场第 4 段，按 Enter　`uv run --locked demo.py bug`　[睇输出](demo-output.md#bug)

**对照**　tests/openresty/booking_fault.lua · 节录写入后超时一支，略去日志同写入前超时嘅另一支。 · demo.py · bug 在副本将 confirmation_id 换成 call_id。 · presentation/demo-output.md · bug

---

## 第 32 页　点样证明重试成功，又冇扣多一个位？

**16:39–16:51**　直接讲，唔使按键　知道重试之后应该独立验收边啲结果。

有个好简单嘅办法，直头唔畀佢试第二次，咪唔会多扣啰。但如果第一次都未写入，小林点算？我哋要佢可以重试，仲要保住原本嗰张飞。

**台上**　请台下讲出点样先算补救成功。

## 第 33 页　重试时，点认得系同一份报名？

**16:51–17:38**　页内按 2 下　分清调用号同确认号，再数位、查名单、对原回执。

好似打两次电话报名，两通电话有两个通话编号，但你得一份申请。上面个错版用咗通话编号认人，即系每次工具调用嘅编号。等到超时，工具话未知结果，模型再叫一次，个号就变咗，程式当咗新申请。下面改用小林原本嗰个确认号，资料库见到已经有呢单，就读返旧记录。点知真系同一张飞？首次写入成功，OpenResty 会记低个回执号。重试之后用佢、名单同小林张飞一齐对。

**台上**　按一下框出每次都会变嘅调用号。再按一下框出唔变嘅确认号，最后指住底下验收标准。

**对照**　agent_testing_demo/booking.py · BookingStore.reserve、book · demo.py · bug · tests/test_booking.py · test_retry_reserves_one_seat · tests/openresty/booking_fault.lua · saved receipt

## 第 34 页　用返同一条测试，再试写入后超时

**17:38–18:25**　页内按 1 下　见到改完代码点样用一条指令再验同一个故障，唔使人手制造超时。

记唔记得开头话，AI 改五版，你就要验五次？头先嗰条测试同超时位置都冇改。今次按一下，佢就照人手验飞嗰几步做，连几时超时都控制到。头次写入同小林收到嗰个号，系咪一样？名单得一笔，仲有九个位。两版都叫过工具两次，但错版剩八个，呢版剩九个。靠数调用次数，分唔到佢有冇做啱。

**台上**　先指住今次终端嘅实跑时间，再对同一轮嘅编号。按一下揭结果。10.80 秒系环境准备好之后预演呢一条测试嘅 pytest 计时，唔包下载模型同首次建镜像。

现场第 5 段，按 Enter　`uv run --locked demo.py fix`　[睇输出](demo-output.md#fix)

**对照**　tests/test_booking.py · test_retry_reserves_one_seat[timeout-after-commit] · presentation/demo-output.md · bug、fix

## 第 35 页　14 个测试，覆盖咗几多报名代码？

**18:25–18:52**　页内按 1 下　识得解释 100% 嘅范围同分母。

呢度嘅一百巴仙只计我哋自己个 Python 报名应用。七十九条可执行语句，同八个分支结果都行过。模型本身、Floci、Lua 同测试工具都唔喺分母入面。

**台上**　先讲上面两个分母，再按一下讲清楚范围。呢个系预演嘅完整报告。

预演或答问用　`uv run --locked demo.py report`　[睇输出](demo-output.md#report)

**对照**　pyproject.toml · source = ["agent_testing_demo"] · demo.py · report · htmlcov/report/index.html · 14 个测试，其中 13 个用 Lambda

---

## 第 36 页　有咗 100% 覆盖率，FDE 点决定呢版交唔交得？

**18:52–19:04**　直接讲，唔使按键　知道今次结果证明到咩，仲要补咩证据。

本机十四个测试都过晒。假如你系主办方，听日要真系开畀几千人用，呢份成绩表够唔够？

**台上**　等一等。请台下讲一件本机仲未试嘅事。

## 第 37 页　客户问「听日开畀几千人用，得唔得？」

**19:04–19:35**　页内按 1 下　区分本机证据同真实环境先至验到嘅事。

今日 Qwen 跟呢句粤语做过一次，唔代表换晒问法同模型都会一样。Floci 验到写入效果，真实 AWS 嘅权限同网络仲要另试。AI 如果加咗一条唔需要嘅入口，或者多叫十次服务，名单都可以完全正确。客户话几千个人一齐用，仲要试埋繁忙时段几耐收到飞。今日呢份本机报告答唔到呢句。

**台上**　两行各讲一个正式环境嘅检查。按一下再加成本同攻击面。

**对照**　tests/test_booking.py · test_model_requests_tool_without_writing、test_retry_reserves_one_seat · 今次只用本机模型同本机 AWS 接口，冇做正式环境测试。

## 第 38 页　仲有 9 个位，点解小林入唔到场？

**19:35–21:13**　页内按 2 下　识得用覆盖率查漏，用测试名追踪，再靠断言验收实际效果。

我依家将读返旧回执嗰行，改成派一个新号。等紧测试嗰阵，顺住呢三行睇。第一，行过晒未？第二，边条测试行过？第三，小林手上张飞，门口张名单认唔认得？两份成绩都系一百分，错版有三个测试捉到个错。开场个电话可以点答？唔好帮小林开张新单。请前台先按原本份申请对名单，核对身份，揾到先补返原本张飞。揾唔到就交畀负责人查，唔好凭手机一句成功就派。呢个版本唔交。企喺小林嗰边，佢要张飞入到场。就系因为我哋照人手验飞咁对埋个号，先捉到呢个错。下次 AI 再改，呢一步会自动再验。

**台上**　即场跑 wrong。等紧嗰阵逐行解释。对终端最后两个编号。按一下出两份结果，再按一下答返门口嗰句。三条失败系写入后超时、同时交同一份申请、换容器重交。

现场第 6 段，按 Enter　`uv run --locked demo.py wrong`　[睇输出](demo-output.md#wrong)

**对照**　demo.py · wrong_receipt、variant · presentation/demo-output.md · report、wrong · booking.py · 原本 return original_id，错版将 original_id 改成 booking_id。

---

## 第 39 页　两个 Agent 一齐交表，点样测会唔会扣多咗？

**21:13–21:23**　直接讲，唔使按键　将原本嘅黑箱测试用喺两个 Lambda一齐报名。

香港站个 Bonus 系同一张订单换一种执行方法。今次我将一前一后嘅两次交表，改为两个助手一齐交，睇吓门口验飞嗰套方法仲用唔用得。

**台上**　时间唔够，可以由第 38 页直接跳到第 47 页。

## 第 40 页　两个请求，究竟系几多份报名？

**21:23–21:44**　页内按 1 下　先分清同一单重交同两个人争位，先可以定预期。

第一行，小林部手机同电脑交咗同一份确认，原本十个位。第二行，小林同阿陈各自确认，今次得返最后一个位。两种情况我都会见到两次请求，但张飞应该点派？

**台上**　先讲上面，再按一下显示下面，畀大家估两边会点。

**对照**　tests/test_booking.py · test_two_lambdas_submit_the_same_confirmation、test_two_people_compete_for_last_seat

## 第 41 页　两边各自跑，点样先会争到同一个位？

**21:44–22:06**　页内按 1 下　睇得出两个独立容器共享嘅资源系乜。

如果每个助手有自己张表，各自都会以为仲有位。所以今次同一条测试入面开两个 Lambda，畀佢哋同一个表名。开另一条测试先用新表。测试完之后，仍然系 pytest 直接查表。

**台上**　指住两条线汇合嘅地方。按一下先出查表嗰条线。

**对照**　tests/test_booking.py · book、test_two_people_compete_for_last_seat · tests/local_stack.py · table、Deployment.deploy

## 第 42 页　pytest 点样一齐交两份申请？

**22:06–22:31**　页内按 2 下　整两次并发请求，沿用同一个公开入口。

开两个工作线程就可以各自调用一个 Lambda。submit 两次先至攞结果，程式有机会同时进行。呢度用小林同阿陈两个唔同确认号。我哋唔保证数据库一毫秒都唔差咁收到两份，只验最后有冇超卖。

**台上**　第一下指出两个 Lambda，第二下指出两份确认。

**对照**　tests/test_booking.py · test_two_people_compete_for_last_seat，略去类型同余位设为 1 嘅准备步骤。

## 第 43 页　点样保证登记同扣位一齐成功？

**22:31–22:52**　页内按 2 下　明白写入条件点样限制重复报名同超卖。

登记同扣位放入同一次 TransactWriteItems。喺 Python 先查到仲有位，唔保证写入嗰下仲有。登记嗰阵，呢个确认号要未用过。扣位嗰阵，剩低至少一个位先得。我将两样放入同一宗交易，任何一样唔得，就两样都唔做。

**台上**　按一下解释认单，第二下解释余位，唔使观众背语法。

**对照**　agent_testing_demo/booking.py · BookingStore.reserve、transact_write_items，两个 ConditionExpression 节录。略去表名、写入项目、扣减表达式同常数 :one = 1。

## 第 44 页　第二次写唔到，应该派飞定拒绝？

**22:52–23:18**　页内按 1 下　同样写唔入，按查到嘅记录决定交返旧飞定拒绝。

资料库唔接受第二次写入，唔代表小林一定报唔到。如果查到同一个确认号已经有张飞，照畀返佢，唔再扣。相反，两个人争一位，迟咗嗰个揾唔到自己份申请，就唔可以攞咗人哋张飞。

**台上**　先行上面，再按一下出下面。同一个确认号先可以攞原本张飞。

**对照**　agent_testing_demo/booking.py · TransactionCanceledException 后用 ConsistentRead 查返同一份确认。

## 第 45 页　点验收两个 Lambda嘅结果？

**23:18–23:42**　页内按 1 下　可以自己写出两个并发情况嘅验收要求。

同一份确认重交，小林两边都要攞到同一个号，名单得一笔。得返一个位，两个人申请，边个先到都得，但只可以一个成功。睇埋名单，个号要属于成功嗰位。

**台上**　按一下框出相同嘅报名笔数。再问观众，净系数到一笔够唔够？

**对照**　tests/test_booking.py · 两条并发测试最后都用 persisted_state 核对编号、笔数同余位。

## 第 46 页　两个助手一齐报名

**23:42–24:24**　页内按 1 下　现场用两个 Lambda 容器验证并发时嘅业务结果。

我唔估计边个助手行得快，亦唔写死小林一定赢。第一个测试只要求一个人成功，一个人被拒，唔可以有负数位。第二个测试就要见到同一个编号。两条都系由同一个入口报名，再独立查表。

**台上**　切去终端。先指住 1 人被拒，再指住同一个编号，返嚟按一下。

现场第 7 段，按 Enter　`uv run --locked demo.py race`　[睇输出](demo-output.md#race)

**对照**　presentation/demo-output.md · race · tests/test_booking.py · test_two_people_compete_for_last_seat、test_two_lambdas_submit_the_same_confirmation

## 第 47 页　Q&A

**24:24–24:38**　直接讲，唔使按键　听众将同一套方法用返喺自己嘅工作。

你返到公司，揾一样做两次就会出事嘅嘢。譬如派优惠券，按完等唔到，用户再按多次。你会查边张表，点知冇派多咗？就算个程式入面冇 Agent，只系用 AI 写代码，一样可以由入口试到结果。

**台上**　先等观众畀一个例子。下页系代码同练习，可以留喺画面答问。

## 第 48 页　下次 AI 改完代码，点知旧问题冇返嚟？

**24:38–25:00**　直接讲，唔使按键　识得由用家角度拣一个动作，将人手核对嘅结果变成可以重跑嘅测试。

AI 改五版，五版都要验。唔使你亲手报五次名。今次写入方法改咗名，测试一行都冇改，大约一分钟跑完十四个。听日写完代码，企喺用家嗰边试一次。你点试、点知佢做啱，就照住写成测试。多谢大家。

**台上**　61.75 秒系今次本机预演 refactor 嘅 pytest 用时，唔包首次准备环境。仓库暂时私有，唔好请台下即刻下载。

预演或答问用　`uv run --locked demo.py refactor`　[睇输出](demo-output.md#refactor)

**对照**　[github.com](https://github.com/alex-au-922/agent-e2e-testing-with-pytest) · README.md · 安装同准备步骤 · demo.py · refactor · presentation/demo-output.md · refactor
