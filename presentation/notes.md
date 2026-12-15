# 用 AI 写代码，还是要测端到端

[PowerPoint](agent-e2e-guangzhou.pptx) · [台上提示](../PRESENTER.md) · [本机预演](demo-output.md)

48 页全部放映。讲解连示范预 25 分钟，另留 5 分钟答问。时间由封面开始计，系编排预算。页内按键只计分步显示，翻页要再按一下。每段现场示范喺终端按一次 Enter，唔计入投影片嘅按键。

## 第 01 页　用 AI 写代码，还是要测端到端

**00:00–00:18**　直接讲，唔使按键　揾出 AI 改完代码之后，边个结果一定唔可以变。

大家好，我系 Alex。假如 AI 帮你重写咗报名程式，画面照样话成功，但你只确认咗一次，名单上面就有两个你。呢个版本，你敢唔敢交畀主办方用？

**台上**　等两秒，畀大家代入做门口验飞嗰个人。

**对照**　AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

## 第 02 页　上次落单，今次报名

**00:18–00:38**　直接讲，唔使按键　将香港站验库存嘅方法用喺报名。

我喺香港搞 Python User Group。上次同 Sky 讲买嘢，落单扣两件货，取消就要加返。今次我将个应用换成报名助手。就算你冇写过代码，识得对张飞同数位，已经可以同我一齐验收。

**台上**　指住右边两条问题。今次主角系写测试嗰个人，Agent 系例子。

**对照**　Testing Python Workflows with Floci，香港站第 7 页

---

## 第 03 页　本机端到端测试点样悭钱、悭时间？100% 覆盖率又有咩用？

**00:38–00:52**　直接讲，唔使按键　知道点解值得喺本机试完整条路。

用 AI 写少咗代码，大家最想快啲知今次改动有冇影响用户。如果每次都要先部署上云，会唔会连自己都嫌麻烦？

**台上**　先讲点解值得做，再问一百分量度紧乜。

## 第 04 页　点解值得喺本机测到尾？

**00:52–01:30**　页内按 2 下　用用户平时嘅入口验收同一个结果，改完可以即刻再试。

我叫 AI 改咗入面个函数名。假如测试一路盯住旧名，个名一改就要修测试，仲未知对用户有冇影响。由报名入口去到入场名单就唔同。只要入口同规矩冇变，我可以用返同一条测试。喺本机预备好服务，每次唔使部署，亦唔使逐次畀钱叫云端模型。

**台上**　先讲改名，按一下显示本机带嚟嘅好处。再按一下出重跑结果。

**对照**　demo.py · refactor，实测改咗方法定义同调用位置。只验证今次改名。 · tests/test_booking.py · book、persisted_state · presentation/demo-output.md · refactor

## 第 05 页　代码覆盖率要几高先够？

**01:30–02:02**　页内按 2 下　分清行过代码同做啱件事。

九成、九成九都听落好多。但你肯放弃边一行？如果漏咗嗰行啱啱系写完名单就停机呢？我哋今次定一百分，讲紧报名程式嘅 Python 语句同分支。就算派飞嗰行真系执行过，个号码啱唔啱，都仲要拎出来对。

**台上**　问大家边一行可以唔试。按一下出 100%，再按一下出蓝色问题。

**对照**　pyproject.toml · tool.coverage.run · demo.py · report、wrong

---

## 第 06 页　小林确认报名一次，系统应该做啲乜？

**02:02–02:12**　直接讲，唔使按键　未睇架构，先讲得出点先算做啱。

唔使识 Python。假设门口由你验飞，活动有十个位，小林净系报自己。报完应该见到乜？

**台上**　等台下讲九个，先揭下一页。

## 第 07 页　同一份报名表交咗两次，应该扣几个位？

**02:12–02:52**　页内按 2 下　先定正常同重试两次都用得嘅验收条件。

上面系平时嘅做法。第一次交表，名单多一笔，空位由十变九。小林张飞上面嗰个号码，就系回执号。下面嗰次有少少麻烦，张表其实交咗，但回执迟咗。助手将同一份申请再交一次。应该仲有几个位？同埋小林应该收到边张飞？

**台上**　先指上面。按一下出下面条路，畀人估。再按一下揭答案。

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat、test_retry_reserves_one_seat

## 第 08 页　Strands Agent 收到报名，边个负责扣位？

**02:52–03:37**　页内按 3 下　认得模型、执行工具嘅助手同储存报名嘅地方。

小林按确认，系统先畀呢份申请一个确认号。中间个机械人系 Strands Agent，即系帮小林做事嘅助手。佢问模型，模型可以要求用报名工具。Strands 叫 Python 工具执行，工具先至会落笔。DynamoDB 就系门口张名单同余位放埋一齐嘅地方。最后，程式将工具攞到嘅号码直接畀返小林。

**台上**　第一下出模型嘅要求，名单仲未变。再按一下追到工具写入。最后对回执同名单。

**对照**　agent_testing_demo/__main__.py · main · agent_testing_demo/booking.py · book、reserve、BookingStore.reserve

---

## 第 09 页　点样喺本机测试呢个 Agent，连埋佢用嘅 AWS 服务一齐试？

**03:37–03:49**　直接讲，唔使按键　知道本机代替边两个 AWS 接口。

如果我只叫一个假工具答成功，点知报名名单真系加咗一笔？我想保留报名程式、Agent 同工具，连埋读写名单一齐跑。

**台上**　下一页揾返头先嗰两个 AWS 接口。

## 第 10 页　Floci 喺本机提供两个 AWS 接口

**03:49–04:27**　页内按 1 下　分清 Floci 模拟嘅两个接口。Qwen 负责推理，工具负责写入。

Floci 系喺自己部机扮演 AWS 服务嘅程式。上面经 Bedrock 将问题交畀本机 Qwen。下面系 Python 工具用 DynamoDB 接口登记同扣位。留意绿色嗰条线，pytest 负责做测试，佢唔问助手做成点，自己直接读表。

**台上**　顺住两行读，按一下出 pytest 嗰条独立查表线。

**对照**　agent_testing_demo/__main__.py · BedrockModel、DynamoDB client · tests/test_booking.py · endpoint、persisted_state · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · Qwen 图标 © 2023 LobeHub，MIT 许可见 presentation/NOTICE.md

## 第 11 页　一条黑箱测试点写？

**04:27–05:25**　页内按 3 下　由真正入口做一次，再独立核对可观察嘅结果。

我哋对住第七页啲步骤睇。book 会开平时嗰个报名程式，攞到回执。第二行由测试自己读表。最后先数位，再对成张名单。右边个列表得一个编号，所以同时验到只得一笔，同埋编号要啱。今次先跑一次正常报名。

**台上**　右边系头先嘅报名步骤。每按一下，对住左边讲一行。切去终端，对同一轮嘅两个编号，再数余位。

现场第 1 段，按 Enter　`uv run --locked demo.py book`　[睇输出](demo-output.md#book)

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat、book、persisted_state · presentation/demo-output.md · book

---

## 第 12 页　Floci、OpenResty 同 coverage.py 喺本机测试各自做啲乜？

**05:25–05:38**　直接讲，唔使按键　由要解决嘅问题拣工具。

有咗第一条验收测试，跟住要搞掂三件事。点样本机跑？点样每次都试到超时？仲有，点知测试有冇行到嗰行代码？

**台上**　三个名读一次就够。下一页由左至右讲。

## 第 13 页　要试啲乜？边件工具帮到手？

**05:38–06:19**　页内按 2 下　由测试需要揾到对应工具，再讲得出睇咩结果。

想用原本嘅 AWS 接口，就叫 Floci 喺本机接。想睇报名成功但收唔到回音，就喺中间加 OpenResty，用 Lua 拖住个回复。想知边条测试行过嗰行，coverage.py 记低行号同测试名。三行都由 pytest 安排。

**台上**　先读第一行。每按一下多一行，讲埋嗰行最右边见到咩。

**对照**　tests/test_booking.py · endpoint、fault_proxy、book · tests/openresty/booking_fault.lua · demo.py · report

## 第 14 页　pytest 点样开齐本机服务？

**06:19–06:57**　页内按 3 下　知道第一次下载乜、边啲共用、边啲每次重新开。

fixture 系 pytest 帮我哋做准备同收尾嘅地方。第一次下载咗个大约 1.83 GB 嘅模型档，之后可以用缓存。上面先开 Qwen 模型服务，再开 Floci 转发请求。同一轮可以共用服务，但每条测试开新表，所以头先扣咗嘅一个位唔会带落下一条。

**台上**　按一下指住开模型，第二下指住开 Floci，第三下指出交畀测试用嘅地址。唔使读类型。

**对照**　tests/test_booking.py · endpoint、table、inference，节录正常测试路径。yield 表达式省略，传出主机地址同映射端口。 · tests/local_model.py · 模型缓存同 SHA-256 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 15 页　点样经 Floci 问本机模型？

**06:57–07:34**　页内按 2 下　分清模型服务同 Floci 嘅分工。

Floci 2.3.0 模拟 Bedrock 嘅对话接口。有代理模式先会转发畀 llama.cpp，喺本机跑 Qwen3 1.7B。程序只见到一个地址。你睇个模型名，同埋发去边。最下面嗰条系我特登用默认配置跑嘅对照，有文字回复，但程式冇派飞。

**台上**　第一下指住模型名。第二下指住地址。最底嘅指令系对照实验，留畀问答。

预演或答问用　`uv run --locked demo.py words`　[睇输出](demo-output.md#words)

**对照**　agent_testing_demo/__main__.py · MODEL_ID、BedrockModel，参数节录 · tests/test_booking.py · endpoint、test_text_only_reply_cannot_complete_booking · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · [github.com](https://github.com/ggml-org/llama.cpp)

## 第 16 页　Strands 点样叫报名工具做嘢？

**07:34–08:13**　页内按 2 下　知道要求用工具同真系执行工具有咩分别。

我将用得嘅工具交畀 Strands，今次只得 reserve，即系留一个位。模型可以提出用佢，Strands 负责执行。reserve 攞住已经确认嘅申请去写名单。张飞嘅编号由工具直接交返畀程式，唔叫模型抄多次。做故障测试嘅时候，工具嘅请求会先经过 OpenResty。

**台上**　第一下框出唯一嘅工具。第二下指住真正写入位置。

**对照**　agent_testing_demo/booking.py · book、内部工具 reserve 同 BookingStore.reserve（两个位置嘅节录） · [github.com](https://github.com/strands-agents/sdk-python)

## 第 17 页　净系问 Qwen，佢识唔识分几时要交表？

**08:13–09:03**　页内按 1 下　亲眼分清工具请求同实际写入。

我经 Floci 直接问本机 Qwen 两句。第一句「我确认报名，帮我留一个位。」佢要求用 reserve。第二句「我净系问吓，唔报名。」佢净系回文字。今次冇交畀 Strands 执行，所以两次都冇落笔。第十一页由报名入口跑，就真系多一笔。

**台上**　切去终端。指住 toolUse 同最尾嘅 0 笔，返嚟按一下。换问法可能会有唔同选择。

现场第 2 段，按 Enter　`uv run --locked demo.py model`　[睇输出](demo-output.md#model)

**对照**　tests/test_booking.py · test_model_requests_tool_without_writing · presentation/demo-output.md · model、book

## 第 18 页　净系追踪 pytest，会漏咗啲乜？

**09:03–09:42**　页内按 2 下　分清执行测试嘅程式同被测嘅程式。

上次我哋睇 AWS Lambda，今次就睇自己部机上面嘅 Python。想知张表写完但未派飞就停机会点，我哋特登停咗第一个报名程式，测试仲喺度。佢先自己查表，再开一个新程式，交返同一份确认。净系量度 pytest，量唔到另外两个程式行过边几行。

**台上**　第一下出写完就停，第二下出查表同重开。留意开两次嘅系报名程式。

**对照**　tests/test_booking.py · test_fresh_process_recovers_booking_after_commit · tests/test_booking.py · book 使用 subprocess.run · pyproject.toml · tool.coverage.run

## 第 19 页　pytest 点样量度每次报名？

**09:42–10:18**　页内按 2 下　认得 pytest 点样喺报名命令外面加量度。

上次要喺 Lambda 容器入面开 coverage。今次 pytest 自己开报名程式，所以我哋喺 book 呢度加一次就得。蓝框下面嗰截系本来嘅报名程式，上面加嘅一截就负责记录。两次报名都会经过呢度。中间嗰个 context 一阵讲。

**台上**　第一次指出报名入口，第二次指出加咗 coverage run。记住外面个 pytest 同里面个报名程式分开跑。

**对照**　tests/test_booking.py · book，节录命令参数并调整换行 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)

## 第 20 页　两次启动，点样出一份报告？

**10:18–10:52**　页内按 1 下　知道点解要分开写，再合并 coverage 数据。

同一份测试开两个独立程式。第一个写完名单就停，第二个攞返回执。开咗 parallel，每个程式有自己嘅档，唔会相互盖过。特登用 os._exit 停机之前，coverage 嘅 _exit 补丁帮我哋储低第一份。呢个方法只处理今次呢种退出方式。

**台上**　按一下出合并同 HTML 报告。有人追问先解释 _exit，呢个唔代表突然断电都储到。

**对照**　pyproject.toml · parallel = true、patch = ["_exit"] · demo.py · report · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/config.html)

## 第 21 页　边条测试开咗呢个程式？

**10:52–11:23**　页内按 2 下　由 pytest 传递测试名，唔使另外发明编号。

每次 pytest 做准备，都知道而家跑紧边条测试。第一行攞个名，准备好张表时一齐交畀测试。你见到 table.test_id，呢度系测试资料入面个名，冇写入报名名单。呢个名之后会跟住两次报名命令。

**台上**　先框住名称来源，再指住传入去嘅位置。

**对照**　tests/test_booking.py · table 同 book，两个位置嘅节录 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 22 页　点样喺报告见返个测试名？

**11:23–11:50**　页内按 2 下　分清储存测试名同显示测试名。

上面跑程式时，用 context 标低今次系边条测试。下面出 HTML 时，show-contexts 将储低嘅名显示返出嚟。两个参数各有各做。

**台上**　一个红框讲写入，一个讲显示。呢两段都系现成示范指令入面自动做嘅。

**对照**　tests/test_booking.py · book · demo.py · report · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 23 页　同一个测试名，一路去到 HTML 报告

**11:50–12:22**　页内按 1 下　跟实一个测试名，由测试去到第 121 行。

条测试个名好长，唔使逐只字背，认住开头嘅 fresh process 就得。pytest 将个名交畀报名命令。到第一个程式喺第一百二十一行停低，coverage 会记低系边条测试行到呢度。合并之后，我哋开网页睇返。

**台上**　由左至右指住四个图标。按一下圈住第 121 行。

**对照**　tests/test_booking.py · test_fresh_process_recovers_booking_after_commit · agent_testing_demo/booking.py · 第 121 行 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 24 页　抽起重开程式嗰条测试，会漏咗边行？

**12:22–13:00**　页内按 2 下　用真实报告分别认出冇行过、行过同边条测试行过。

我预先跑咗两份报告。第一份抽起重开程式嗰条，其他十三条都过晒，但第一百二十一行系红色。加返嗰条，右手边出现一个 context。按落去，个名同上一页一样。跟住我会净系跑呢一条，睇吓重开之后真系攞返边个号码。

**台上**　先睇红行。第一次按出完整报告嗰行，第二次按开测试名。呢页系本机报告截图。

预演或答问用　`uv run --locked demo.py gap`　[睇输出](demo-output.md#gap)

**对照**　demo.py · gap、report · htmlcov/gap 同 htmlcov/report · booking.py 第 121 行 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 25 页　写完就停，重开揾唔揾得返张飞？

**13:00–13:51**　页内按 1 下　用退出前后两个编号验收恢复，再由报告追返测试名。

第一个程式写完就停，张飞未交畀小林。pytest 自己查名单，抄低原本个编号。新程式只收到同一份确认，冇收到答案。睇吓新程式交返嚟嗰张飞，号码系咪一样？跟住开报告，按一百二十一行嘅 1 ctx。

**台上**　终端先对两个编号，再开 htmlcov/restart 入面嘅 booking.py。返嚟按一下。

现场第 3 段，按 Enter　`uv run --locked demo.py restart`　[睇输出](demo-output.md#restart)

**对照**　tests/test_booking.py · test_fresh_process_recovers_booking_after_commit · demo.py · restart · presentation/demo-output.md · restart

---

## 第 26 页　正常报名试过喇，点样喺本机重现超时？

**13:51–14:02**　直接讲，唔使按键　拣得准喺写入之前定之后制造故障。

正常报名同重开我哋都试到。再难少少，如果个程式冇停，只系等唔到回音，点知佢会点做？

**台上**　先问大家收唔到回执，有冇可能已经扣咗位。

## 第 27 页　同样收唔到回执，下一步可以好唔同

**14:02–14:36**　页内按 1 下　分清未写入、已写入同应该停止嘅情况。

名额满咗，当然唔应该派飞。但超时麻烦好多。假如张表未送到，重试要帮小林登记。如果已经写好咗，就要揾返嗰笔。如果两次都冇回音，助手都唔可以讲成功。企喺小林嗰边，单靠等唔到回复，分唔出中间两种。

**台上**　按一下框出中间两行。下一页介绍点样拣超时嘅位置。

**对照**　tests/test_booking.py · test_sold_out_booking_leaves_no_record_or_receipt、test_retry_reserves_one_seat、test_two_timeouts_stop_without_a_receipt

## 第 28 页　OpenResty 点样控制边一刻超时？

**14:36–15:11**　页内按 1 下　认识请求经过代理同直接查表两条路。

OpenResty 用 Nginx 接请求，可以执行 Lua 呢种编程语言。图上面系报名工具写表条路，代理可以喺交畀 Floci 之前等，或者等 Floci 写完再拖住回复。问模型嗰啲请求照常转发。下面嗰条系 pytest 查表嘅路，完全唔经代理。

**台上**　由左到右讲写入，再按一下出直接查表嘅绿线。

**对照**　tests/test_booking.py · fault_proxy、book、persisted_state · tests/openresty/nginx.conf · tests/openresty/booking_fault.lua · [openresty.org](https://openresty.org/en/)

## 第 29 页　每条测试点样拣用边条 Lua 规则？

**15:11–15:42**　页内按 2 下　将一个测试参数对返代理实际执行嘅规则。

pytest 开代理嗰阵，将今次拣嘅故障写入 fault_mode.lua。上面系 OpenResty 嘅配置，收到请求就行 booking_fault。下面系 Lua 喺程式开头读返今次个模式。换个测试就用另一份设置。SDK 一次请求只试一次，后面见到嘅重试就系助手再次叫工具。

**台上**　按一下指出边度叫 Lua，第二下指出边度读设置。

**对照**　tests/test_booking.py · fault_proxy 写入 fault_mode.lua，再挂载到代理容器。 · tests/openresty/nginx.conf · access_by_lua_block · tests/openresty/booking_fault.lua

## 第 30 页　情况一　未写入就超时

**15:42–16:15**　页内按 2 下　见到未写入时，知道重试要真正登记。

头先嘅设置拣咗写入前超时。Lua 行到呢度会等四秒，工具只等两秒就放弃等回复。第一次根本未交畀 Floci，所以仲有十个位。下一次代理放行，工具先至真正登记。呢条命令会将写入前同写入后各试一次。

**台上**　一按出超时，第二下出重试。台上唔使另外跑，下一页现场试第二种。

预演或答问用　`uv run --locked demo.py timeouts`　[睇输出](demo-output.md#timeouts)

**对照**　tests/openresty/booking_fault.lua · timeout-before-commit，先等 4 秒，冇转交第一次写入。 · agent_testing_demo/__main__.py · read_timeout=2、total_max_attempts=1 · tests/test_booking.py · test_retry_reserves_one_seat

## 第 31 页　情况二　写完名单先超时

**16:15–17:08**　页内按 3 下　睇到第一次已经扣位。错版将重试当新报名，先至会扣多次。

左边系 OpenResty 嘅 Lua，右边系小林张报名表。第一下，申请已经交到 Floci，仲有九个位。第二下，拖住回复四秒，工具等两秒，唔知写入成功未。模型再要求交表，助手照做。我喺副本特登改错一行，令程式以为第二次交表系新报名。大家估吓，最后仲有几个位？

**台上**　第一下出写入成功，第二下出超时再交。跑 bug，指住 assert 8 == 9。第三下揭晓点解。

现场第 4 段，按 Enter　`uv run --locked demo.py bug`　[睇输出](demo-output.md#bug)

**对照**　tests/openresty/booking_fault.lua · 节录写入成功一支，略去状态检查同日志。 · demo.py · bug 在副本将 confirmation_id 换成 call_id。 · presentation/demo-output.md · bug

---

## 第 32 页　点样证明重试成功，又冇扣多一个位？

**17:08–17:20**　直接讲，唔使按键　知道重试之后应该独立验收边啲结果。

有个好简单嘅办法，直头唔畀佢试第二次，咪唔会多扣啰。但如果第一次都未写入，小林点算？我哋要佢可以重试，仲要保住原本嗰张飞。

**台上**　请台下讲出点样先算补救成功。

## 第 33 页　重试时，点认得系同一份报名？

**17:20–18:07**　页内按 2 下　分清调用号同确认号，再数位、查名单、对原回执。

好似打两次电话报名，两通电话有两个通话编号，但你得一份申请。上面用工具调用号认单，第二次就当咗新申请。下面改用小林原本嗰个确认号，资料库见到已经有呢单，就读返旧记录。点知真系同一张飞？首次写入成功，OpenResty 会记低个回执号。重试之后用佢、名单同小林张飞一齐对。

**台上**　按一下框出每次都会变嘅调用号。再按一下框出唔变嘅确认号，最后指住底下验收标准。

**对照**　agent_testing_demo/booking.py · BookingStore.reserve、book · demo.py · bug · tests/test_booking.py · test_retry_reserves_one_seat · tests/openresty/booking_fault.lua · saved receipt

## 第 34 页　用返同一条测试，再试写入后超时

**18:07–18:58**　页内按 1 下　故障同输入不变，确认只修正识别申请嘅方式。

头先嗰条测试同超时位置都冇改。第一次写入嗰个号码由代理记低。第二个系小林真正收到嘅回执。你帮我对吓，两行系咪一样？再睇张名单，确认得一笔，九个位。之前同依家都叫过工具两次，所以单靠数调用次数分唔到啱定错。

**台上**　现场先比对同一轮两个编号。按一下显示结果，再指返第 31 页嗰个 8。

现场第 5 段，按 Enter　`uv run --locked demo.py fix`　[睇输出](demo-output.md#fix)

**对照**　tests/test_booking.py · test_retry_reserves_one_seat[timeout-after-commit] · presentation/demo-output.md · bug、fix

## 第 35 页　14 个测试，覆盖咗几多报名代码？

**18:58–19:25**　页内按 1 下　识得解释 100% 嘅范围同分母。

上面一百巴仙只计我哋自己个 Python 报名应用。九十六条可执行语句，同十二个分支结果都行过。模型本身、Floci、Lua 同测试工具都唔喺分母入面。

**台上**　先讲左边两个分母，再按一下指出报告总数。呢个系预演嘅完整报告。

预演或答问用　`uv run --locked demo.py report`　[睇输出](demo-output.md#report)

**对照**　pyproject.toml · source = ["agent_testing_demo"] · demo.py · report · htmlcov/report/index.html · 14 个测试，含 tests/test_cli.py

---

## 第 36 页　本机测试过晒，我哋可以讲得出啲乜？

**19:25–19:37**　直接讲，唔使按键　知道今次结果证明到咩，仲要补咩证据。

本机通过晒，一百分。假如你系主办方，听日要真系开畀几千人用，呢份成绩表够唔够？

**台上**　等一等。请台下讲一件本机仲未试嘅事。

## 第 37 页　本机过晒，上线前仲要试乜？

**19:37–20:08**　页内按 1 下　区分本机证据同真实环境先至验到嘅事。

今日 Qwen 跟呢句粤语做过一次，唔代表换晒问法同模型都会一样。Floci 验到写入效果，真实 AWS 嘅权限同网络仲要另试。AI 如果加咗一条唔需要嘅入口，或者多叫十次服务，名单都可以完全正确。权限、入口同资源用量都要有人睇。

**台上**　两行各讲一个正式环境嘅检查。按一下再加成本同攻击面。

**对照**　tests/test_booking.py · test_model_requests_tool_without_writing、test_retry_reserves_one_seat · 今次只用本机模型同本机 AWS 接口，冇做正式环境测试。

## 第 38 页　两份报告都系 100%，点知边份做啱？

**20:08–21:15**　页内按 1 下　识得用覆盖率查漏，用测试名追踪，再靠断言验收实际效果。

我依家将读返旧回执嗰行，改成派一个新号。等紧测试嗰阵，顺住呢三行睇。第一，行过晒未？第二，边条测试行过？第三，小林手上张飞，门口张名单认唔认得？两份成绩都系一百分，错版有三个测试捉到个错。AI 听日点改都好，我验嘅都系小林最后攞到咩。

**台上**　即场跑 wrong。等紧嗰阵逐行解释。先估覆盖率，再按一下出两份结果。三条失败系写入后超时、同时交同一份申请、重开程式。

现场第 6 段，按 Enter　`uv run --locked demo.py wrong`　[睇输出](demo-output.md#wrong)

**对照**　demo.py · wrong_receipt、variant · presentation/demo-output.md · report、wrong · booking.py · 原本 return original_id, False，错版将 original_id 改成 booking_id。

---

## 第 39 页　两个 Agent 一齐交表，点样测会唔会扣多咗？

**21:15–21:25**　直接讲，唔使按键　将原本嘅黑箱测试用喺两个程式一齐报名。

香港站个 Bonus 系同一张订单换一种执行方法。今次我将一前一后嘅两次交表，改为两个助手一齐交，睇吓门口验飞嗰套方法仲用唔用得。

**台上**　时间唔够，可以由第 38 页直接跳到第 47 页。

## 第 40 页　两个请求，究竟系几多份报名？

**21:25–21:46**　页内按 1 下　先分清同一单重交同两个人争位，先可以定预期。

第一行，小林部手机同电脑交咗同一份确认，原本十个位。第二行，小林同阿陈各自确认，今次得返最后一个位。两种情况我都会见到两次请求，但张飞应该点派？

**台上**　先讲上面，再按一下显示下面，畀大家估两边会点。

**对照**　tests/test_booking.py · test_two_processes_submit_the_same_confirmation、test_two_people_compete_for_last_seat

## 第 41 页　两边各自跑，点样先会争到同一个位？

**21:46–22:08**　页内按 1 下　睇得出两个独立程式共享嘅资源系乜。

如果每个助手有自己张表，各自都会以为仲有位。所以今次同一条测试入面开两个程式，畀佢哋同一个表名。开另一条测试先用新表。测试完之后，仍然系 pytest 直接查表。

**台上**　指住两条线汇合嘅地方。按一下先出查表嗰条线。

**对照**　tests/test_booking.py · table、book、test_two_people_compete_for_last_seat

## 第 42 页　pytest 点样一齐交两份申请？

**22:08–22:33**　页内按 2 下　整两次并发请求，沿用同一个公开入口。

开两个工作线程就可以各自跑一条报名指令。submit 两次先至攞结果，程式有机会同时进行。呢度用小林同阿陈两个唔同确认号。我哋唔保证数据库一毫秒都唔差咁收到两份，只验最后有冇超卖。

**台上**　第一次指出两个工作线程，第二次指出两份确认。

**对照**　tests/test_booking.py · test_two_people_compete_for_last_seat，调整换行，attempt 缩写成 a。

## 第 43 页　点样保证登记同扣位一齐成功？

**22:33–22:54**　页内按 2 下　明白写入条件点样限制重复报名同超卖。

登记同扣位放入同一次 TransactWriteItems。喺 Python 先查到仲有位，唔保证写入嗰下仲有。登记嗰阵，呢个确认号要未用过。扣位嗰阵，剩低至少一个位先得。我将两样放入同一宗交易，任何一样唔得，就两样都唔做。

**台上**　按一下解释认单，第二下解释余位，唔使观众背语法。

**对照**　agent_testing_demo/booking.py · BookingStore.reserve、transact_write_items，两个 ConditionExpression 节录。

## 第 44 页　第二次写唔到，应该派飞定拒绝？

**22:54–23:20**　页内按 1 下　同样写唔入，按查到嘅记录决定交返旧飞定拒绝。

资料库唔接受第二次写入，唔代表小林一定报唔到。如果查到同一个确认号已经有张飞，照畀返佢，唔再扣。相反，两个人争一位，迟咗嗰个揾唔到自己份申请，就唔可以攞咗人哋张飞。

**台上**　先行上面，再按一下出下面。同一个确认号先可以攞原本张飞。

**对照**　agent_testing_demo/booking.py · TransactionCanceledException 后用 ConsistentRead 查返同一份确认。

## 第 45 页　点验收两个程式嘅结果？

**23:20–23:44**　页内按 1 下　可以自己写出两个并发情况嘅验收要求。

同一份确认重交，小林两边都要攞到同一个号，名单得一笔。得返一个位，两个人申请，边个先到都得，但只可以一个成功。睇埋名单，个号要属于成功嗰位。

**台上**　按一下框出相同嘅报名笔数。再问观众，净系数到一笔够唔够？

**对照**　tests/test_booking.py · 两条并发测试最后都用 persisted_state 核对编号、笔数同余位。

## 第 46 页　两个助手一齐报名

**23:44–24:26**　页内按 1 下　现场用两个真实程式验证并发时嘅业务结果。

我唔估计边个助手行得快，亦唔写死小林一定赢。第一个测试只要求一个人成功，一个人被拒，唔可以有负数位。第二个测试就要见到同一个编号。两条都系由同一个入口报名，再独立查表。

**台上**　切去终端。先指住 1 人被拒，再指住同一个编号，返嚟按一下。

现场第 7 段，按 Enter　`uv run --locked demo.py race`　[睇输出](demo-output.md#race)

**对照**　presentation/demo-output.md · race · tests/test_booking.py · test_two_people_compete_for_last_seat、test_two_processes_submit_the_same_confirmation

## 第 47 页　Q&A

**24:26–24:45**　直接讲，唔使按键　听众将同一套方法用返喺自己嘅工作。

你返到公司，揾一样做两次就会出事嘅嘢。譬如派优惠券，按完等唔到，用户再按多次。你会查边张表，点知冇派多咗？就算个程式入面冇 Agent，只系用 AI 写代码，一样可以由入口试到结果。

**台上**　先等观众畀一个例子。下页系代码同练习，可以留喺画面答问。

## 第 48 页　AI 改完代码，你会点验收？

**24:45–25:00**　直接讲，唔使按键　记得可以即刻拿去用嘅方法，同埋重现改名实验嘅位置。

今次我改咗写入方法个名，十四个测试照过，一行测试都冇改。报名助手只系个例子。下次叫 AI 改代码之前，你试吓先讲清楚，有咩结果一定要保持一样。多谢大家。

**台上**　现阶段仓库系私人，唔好请台下即刻下载。获权限之后，可以跟 README 嘅步骤准备。

预演或答问用　`uv run --locked demo.py refactor`　[睇输出](demo-output.md#refactor)

**对照**　[github.com](https://github.com/alex-au-922/agent-e2e-testing-with-pytest) · README.md · 安装同准备步骤 · demo.py · refactor
