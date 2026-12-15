# 用 AI 写代码，还是要测端到端

[PowerPoint](agent-e2e-guangzhou.pptx) · [台上提示](../PRESENTER.md) · [本机预演](demo-output.md)

48 页全部放映。讲解连示范预 25 分钟，另留 5 分钟答问。时间由封面开始计，系编排预算。页内按键只计分步显示，翻页要再按一下。每段现场示范喺终端按一次 Enter，唔计入投影片嘅按键。

## 第 01 页　用 AI 写代码，还是要测端到端

**00:00–00:18**　直接讲，唔使按键　站喺负责交付嗰个人嘅位置，谂清楚点先算系统做啱。

大家好，我系 Alex。假设你用 AI 写咗套报名系统，琴晚畀客户试，五次都报到名。到咗今日，最怕收到边个电话？

**台上**　讲到「今日」先翻页。系假设嘅客户现场，唔好当成真实事故。

**对照**　AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

## 第 02 页　仲有十分钟开场，门口验唔到张飞

**00:18–00:50**　页内按 1 下　门口排紧队，客户要我即场决定应唔应该叫小林再报一次。

我系香港 Python User Group 嘅 Alex。香港站上次验库存，今次我哋去门口验飞。假设你系 FDE，即系落到客户现场，负责将系统交到人哋手上嘅工程师。主办方打嚟话，小林部手机明明有飞，但个编号同名单对唔上，后面仲排紧队。跟住佢问你呢句。

**台上**　按一下先出客户嗰句。停一停，等大家真系拣一次。

**对照**　假设嘅验收场景。应用测试回执同名单编号，冇模拟现场闸机。 · demo.py · wrong、bug · Testing Python Workflows with Floci，香港站第 7 页

---

## 第 03 页　点解 FDE 要喺本机测到尾？100% 覆盖率够唔够交货？

**00:50–01:02**　直接讲，唔使按键　识得讲出点解应该喺客户用之前，自己重现一次故障。

你有冇办法喺佢打呢个电话之前，已经试过最怕出事嗰一步？如果开发团队话覆盖率有一百分，咁又够唔够？

**台上**　先问点解值得喺本机试，下一页等大家估再报一次嘅代价。

## 第 04 页　你敢唔敢叫客户再报一次？

**01:02–01:44**　页内按 2 下　将客户唔敢乱试嘅一步变成可以重跑嘅端到端测试。

假如张名单已经有小林，再开一份申请，可能白白食咗另一个人个位。但如果仲未写入就叫佢走，小林就真系冇位。你喺客户面前会点做？先查原本嗰笔申请。交付之前就应该喺自己部机试齐两种情况。每次都由真正报名入口入去，自己查名单。AI 点改入面嘅写法都好，呢个验收方法仲用得。

**台上**　按一下出本机做法，再按一下出下次改版。讲清楚重试同一份确认，同开多份申请有咩分别。

**对照**　demo.py · refactor，实测改咗方法定义同调用位置。只验证今次改名。 · tests/test_booking.py · book、persisted_state、test_retry_reserves_one_seat

## 第 05 页　代码覆盖率要几高先够？

**01:44–02:12**　页内按 2 下　识得追问派飞嗰行执行过之后，究竟派啱未。

九成九听落好多，但系漏咗嗰行啱啱系超时之后派飞呢？我哋用覆盖率揾漏测。要答门口嗰个电话，仲要对埋实际派咗边张飞。

**台上**　问大家边一行可以唔试。第一下出 100%，第二下出门口嗰条问题。

**对照**　pyproject.toml · tool.coverage.run · demo.py · report、wrong

---

## 第 06 页　小林确认报名一次，系统应该做啲乜？

**02:12–02:20**　直接讲，唔使按键　未睇架构，先讲得出点先算做啱。

唔使识 Python。假设门口由你验飞，活动有十个位，小林净系报自己。报完应该见到乜？

**台上**　等台下讲九个，先揭下一页。

## 第 07 页　同一份报名表交咗两次，应该扣几个位？

**02:20–02:57**　页内按 2 下　先定正常同重试两次都用得嘅验收条件。

上面系平时嘅做法。第一次交表，名单多一笔，空位由十变九。小林张飞上面嗰个号码，就系回执号。下面嗰次有少少麻烦，张表其实交咗，但回执迟咗。助手将同一份申请再交一次。应该仲有几个位？同埋小林应该收到边张飞？

**台上**　先指上面。按一下出下面条路，畀人估。再按一下揭答案。

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat、test_retry_reserves_one_seat

## 第 08 页　Strands Agent 收到报名，边个负责扣位？

**02:57–03:39**　页内按 3 下　认得模型、执行工具嘅助手同储存报名嘅地方。

小林按确认，系统先畀呢份申请一个确认号。中间个机械人系 Strands Agent，即系帮小林做事嘅助手。佢问模型，模型可以要求用报名工具。Strands 叫 Python 工具执行，工具先至会落笔。DynamoDB 就系门口张名单同余位放埋一齐嘅地方。最后，程式将工具攞到嘅号码直接畀返小林。

**台上**　第一下出模型嘅要求，名单仲未变。再按一下追到工具写入。最后对回执同名单。

**对照**　agent_testing_demo/__main__.py · main · agent_testing_demo/booking.py · book、reserve、BookingStore.reserve

---

## 第 09 页　点样喺本机测试呢个 Agent，连埋佢用嘅 AWS 服务一齐试？

**03:39–03:49**　直接讲，唔使按键　知道本机代替边两个 AWS 接口。

如果我只叫一个假工具答成功，点知报名名单真系加咗一笔？我想保留报名程式、Agent 同工具，连埋读写名单一齐跑。

**台上**　下一页揾返头先嗰两个 AWS 接口。

## 第 10 页　Floci 喺本机提供两个 AWS 接口

**03:49–04:24**　页内按 1 下　分清 Floci 模拟嘅两个接口。Qwen 负责推理，工具负责写入。

Floci 系喺自己部机扮演 AWS 服务嘅程式。上面经 Bedrock 将问题交畀本机 Qwen。下面系 Python 工具用 DynamoDB 接口登记同扣位。留意绿色嗰条线，pytest 负责做测试，佢唔问助手做成点，自己直接读表。

**台上**　顺住两行读，按一下出 pytest 嗰条独立查表线。

**对照**　agent_testing_demo/__main__.py · BedrockModel、DynamoDB client · tests/test_booking.py · endpoint、persisted_state · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · Qwen 图标 © 2023 LobeHub，MIT 许可见 presentation/NOTICE.md

## 第 11 页　睇唔到里面嘅代码，点验收张飞？

**04:24–05:22**　页内按 3 下　由真正入口做一次，再独立核对可观察嘅结果。

如果 mock 指定要用旧函数名，AI 改名之后，张飞仲用得，测试已经坏咗。睇返第七页，小林只关心张飞。book 开报名程式，攞到回执。之后由测试自己读表。最后先数位，再对成张名单。右边个列表得一个编号，所以同时验到只得一笔，同埋编号要啱。今次先跑一次正常报名。

**台上**　右边系头先嘅报名步骤。每按一下，对住左边讲一行。切去终端，对同一轮嘅两个编号，再数余位。

现场第 1 段，按 Enter　`uv run --locked demo.py book`　[睇输出](demo-output.md#book)

**对照**　tests/test_booking.py · test_one_confirmation_takes_one_seat、book、persisted_state。略去类型同打印结果。 · presentation/demo-output.md · book

---

## 第 12 页　Floci、OpenResty 同 coverage.py 喺本机测试各自做啲乜？

**05:22–05:32**　直接讲，唔使按键　由要解决嘅问题拣工具。

有咗第一条验收测试，跟住要搞掂三件事。点样本机跑？点样每次都试到超时？仲有，点知测试有冇行到嗰行代码？

**台上**　三个名读一次就够。下一页由左至右讲。

## 第 13 页　要试啲乜？边件工具帮到手？

**05:32–06:10**　页内按 2 下　由测试需要揾到对应工具，再讲得出睇咩结果。

想用原本嘅 AWS 接口，就叫 Floci 喺本机接。想睇报名成功但收唔到回音，就喺中间加 OpenResty，用 Lua 拖住个回复。想知边条测试行过嗰行，coverage.py 记低行号同测试名。三行都由 pytest 安排。

**台上**　先读第一行。每按一下多一行，讲埋嗰行最右边见到咩。

**对照**　tests/test_booking.py · endpoint、fault_proxy、book · tests/openresty/booking_fault.lua · demo.py · report

## 第 14 页　pytest 点样开齐本机服务？

**06:10–06:48**　页内按 3 下　知道第一次下载乜、边啲共用、边啲每次重新开。

fixture 系 pytest 帮我哋做准备同收尾嘅地方。第一次下载咗个大约 1.83 GB 嘅模型档，之后可以用缓存。上面先开 Qwen 模型服务，再开 Floci 转发请求。同一轮可以共用服务，但每条测试开新表，所以头先扣咗嘅一个位唔会带落下一条。

**台上**　按一下指住开模型，第二下指住开 Floci，第三下指出交畀测试用嘅地址。唔使读类型。

**对照**　tests/test_booking.py · endpoint、table、inference，节录代理模式一路，略去类型、分支同容器配置。yield 交出主机地址同映射端口。 · tests/local_model.py · 模型缓存同 SHA-256 · [docs.pytest.org](https://docs.pytest.org/en/stable/how-to/fixtures.html)

## 第 15 页　点样经 Floci 问本机模型？

**06:48–07:25**　页内按 2 下　分清模型服务同 Floci 嘅分工。

Floci 2.3.0 模拟 Bedrock 嘅对话接口。有代理模式先会转发畀 llama.cpp，喺本机跑 Qwen3 1.7B。程序只见到一个地址。你睇个模型名，同埋发去边。最下面嗰条系我特登用默认配置跑嘅对照，有文字回复，但程式冇派飞。

**台上**　第一下指住模型名。第二下指住地址。最底嘅指令系对照实验，留畀问答。

预演或答问用　`uv run --locked demo.py words`　[睇输出](demo-output.md#words)

**对照**　agent_testing_demo/__main__.py · MODEL_ID、BedrockModel，参数节录 · tests/test_booking.py · endpoint、test_text_only_reply_cannot_complete_booking · [github.com](https://github.com/floci-io/floci/blob/2.3.0/docs/services/bedrock-runtime.md) · [huggingface.co](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF) · [github.com](https://github.com/ggml-org/llama.cpp)

## 第 16 页　Strands 点样叫报名工具做嘢？

**07:25–08:04**　页内按 3 下　知道要求用工具同真系执行工具有咩分别。

程式用 BOOKING_INSTRUCTIONS 交代，只处理确认咗嘅报名，第一次结果未明先再试一次。我交畀 Strands 嘅工具只得 reserve，即系留一个位。模型可以提出用佢，Strands 负责执行。reserve 攞住已经确认嘅申请去写名单。张飞嘅编号由工具直接交返畀程式，唔叫模型抄多次。做故障测试嘅时候，工具嘅请求会先经过 OpenResty。

**台上**　第一下框出唯一嘅工具。第二下指住真正写入位置。再按一下，收好编号，唔使模型再抄。

**对照**　agent_testing_demo/booking.py · book、内部工具 reserve 同 BookingStore.reserve。节录正常路径，略去错误处理同 hooks。 · [github.com](https://github.com/strands-agents/sdk-python)

## 第 17 页　净系问 Qwen，佢识唔识分几时要交表？

**08:04–08:50**　页内按 1 下　亲眼分清工具请求同实际写入。

我经 Floci 直接问本机 Qwen 两句。第一句「我确认报名，帮我留一个位。」佢要求用 reserve。第二句「我净系问吓，唔报名。」佢净系回文字。今次冇交畀 Strands 执行，所以两次都冇落笔。第十一页由报名入口跑，就真系多一笔。

**台上**　切去终端。指住 toolUse 同最尾嘅 0 笔，返嚟按一下。换问法可能会有唔同选择。

现场第 2 段，按 Enter　`uv run --locked demo.py model`　[睇输出](demo-output.md#model)

**对照**　tests/test_booking.py · test_model_requests_tool_without_writing · presentation/demo-output.md · model、book

## 第 18 页　净系追踪 pytest，会漏咗啲乜？

**08:50–09:27**　页内按 2 下　分清执行测试嘅程式同被测嘅程式。

上次我哋睇 AWS Lambda，今次就睇自己部机上面嘅 Python。想知张表写完但未派飞就停机会点，我哋特登停咗第一个报名程式，测试仲喺度。佢先自己查表，再开一个新程式，交返同一份确认。净系量度 pytest，量唔到另外两个程式行过边几行。

**台上**　第一下出写完就停，第二下出查表同重开。留意开两次嘅系报名程式。

**对照**　tests/test_booking.py · test_fresh_process_recovers_booking_after_commit · tests/test_booking.py · book 使用 subprocess.run · pyproject.toml · tool.coverage.run

## 第 19 页　pytest 点样量度每次报名？

**09:27–10:03**　页内按 2 下　认得 pytest 点样喺报名命令外面加量度。

上次要喺 Lambda 容器入面开 coverage。今次 pytest 自己开报名程式，所以我哋喺 book 呢度加一次就得。下面框住嗰截系本来嘅报名程式，上面加嘅一截就负责记录。两次报名都会经过呢度。中间嗰个 context 一阵讲。

**台上**　第一次指出报名入口，第二次指出加咗 coverage run。记住外面个 pytest 同里面个报名程式分开跑。

**对照**　tests/test_booking.py · book，节录命令参数并调整换行。略去类型、提示词同超时等选项。 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/commands/cmd_run.html)

## 第 20 页　两次启动，点样出一份报告？

**10:03–10:35**　页内按 1 下　知道点解要分开写，再合并 coverage 数据。

同一份测试开两个独立程式。第一个写完名单就停，第二个攞返回执。开咗 parallel，每个程式有自己嘅档，唔会相互盖过。特登用 os._exit 停机之前，coverage 嘅 _exit 补丁帮我哋储低第一份。呢个方法只处理今次呢种退出方式。

**台上**　按一下出合并同 HTML 报告。有人追问先解释 _exit，呢个唔代表突然断电都储到。

**对照**　pyproject.toml · parallel = true、patch = ["_exit"] · demo.py · report · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/config.html)

## 第 21 页　边条测试开咗呢个程式？

**10:35–11:06**　页内按 2 下　由 pytest 传递测试名，唔使另外发明编号。

每次 pytest 做准备，都知道而家跑紧边条测试。先睇最底嗰行攞个名，准备好张表时一齐交畀测试。你见到 table.test_id，呢度系测试资料入面个名，冇写入报名名单。呢个名之后会跟住两次报名命令。

**台上**　先框住名称来源，再指住传入去嘅位置。

**对照**　tests/test_booking.py · BookingTable 同 table，略去建表同清理步骤 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 22 页　点样喺报告见返个测试名？

**11:06–11:33**　页内按 2 下　分清储存测试名同显示测试名。

上面跑程式时，用 context 标低今次系边条测试。下面出 HTML 时，show-contexts 将储低嘅名显示返出嚟。两个参数各有各做。

**台上**　一个红框讲写入，一个讲显示。呢两段都系现成示范指令入面自动做嘅。

**对照**　tests/test_booking.py · book · demo.py · report · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 23 页　同一个测试名，一路去到 HTML 报告

**11:33–12:02**　页内按 1 下　跟实一个测试名，由测试去到第 121 行。

条测试个名好长，唔使逐只字背，认住开头嘅 fresh process 就得。pytest 将个名交畀报名命令。下面你见到，写入成功同打开演习设置两个条件齐先会进入第一百二十一行。呢度特登退出，下一句派飞就行唔到。coverage 会记低系边条测试行到呢度。合并之后，我哋开网页睇返。

**台上**　由左至右指住四个图标。按一下指出第 121 行，下一页先揭晓报告。

**对照**　tests/test_booking.py · test_fresh_process_recovers_booking_after_commit · agent_testing_demo/booking.py · 119–124 行，略去注释 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 24 页　抽起重开程式嗰条测试，会漏咗边行？

**12:02–12:38**　页内按 2 下　用真实报告分别认出冇行过、行过同边条测试行过。

我预先跑咗两份报告。第一份抽起重开程式嗰条，其他十三条都过晒，但第一百二十一行系红色。加返嗰条，右手边出现一个 context。按落去，个名同上一页一样。跟住我会净系跑呢一条，睇吓重开之后真系攞返边个号码。

**台上**　先睇红行。第一次按出完整报告嗰行，第二次按开测试名。呢页系本机报告截图。

预演或答问用　`uv run --locked demo.py gap`　[睇输出](demo-output.md#gap)

**对照**　demo.py · gap、report · htmlcov/gap 同 htmlcov/report · booking.py 第 121 行 · [coverage.readthedocs.io](https://coverage.readthedocs.io/en/latest/contexts.html)

## 第 25 页　写完就停，重开揾唔揾得返张飞？

**12:38–13:26**　页内按 1 下　用退出前后两个编号验收恢复，再由报告追返测试名。

第一个程式写完就停，张飞未交畀小林。pytest 自己查名单，抄低原本个编号。新程式只收到同一份确认，冇收到答案。睇吓新程式交返嚟嗰张飞，号码系咪一样？跟住开报告，按一百二十一行嘅 1 ctx。

**台上**　终端先对两个编号，再开 htmlcov/restart 入面嘅 booking.py。返嚟按一下。

现场第 3 段，按 Enter　`uv run --locked demo.py restart`　[睇输出](demo-output.md#restart)

**对照**　tests/test_booking.py · test_fresh_process_recovers_booking_after_commit · demo.py · restart · presentation/demo-output.md · restart

---

## 第 26 页　客户话「等极都冇回音。」点用 OpenResty 重现两种超时？

**13:26–13:37**　直接讲，唔使按键　拣得准喺写入之前定之后制造故障。

正常报名同重开我哋都试到。再难少少，如果个程式冇停，只系等唔到回音，点知佢会点做？

**台上**　先问大家收唔到回执，有冇可能已经扣咗位。

## 第 27 页　同样收唔到回执，下一步可以好唔同

**13:37–14:11**　页内按 1 下　分清未写入、已写入同应该停止嘅情况。

名额满咗，当然唔应该派飞。但超时麻烦好多。假如张表未送到，重试要帮小林登记。如果已经写好咗，就要揾返嗰笔。如果两次都冇回音，助手都唔可以讲成功。企喺小林嗰边，单靠等唔到回复，分唔出中间两种。

**台上**　按一下框出中间两行。下一页介绍点样拣超时嘅位置。

**对照**　tests/test_booking.py · test_sold_out_booking_leaves_no_record_or_receipt、test_retry_reserves_one_seat、test_two_timeouts_stop_without_a_receipt

## 第 28 页　点样再试一次，先唔会搞乱客户张名单？

**14:11–14:51**　页内按 2 下　分清两条路。助手经过代理交表，pytest 绕过代理独立查表。

上面系写入。OpenResty 系一个用 Nginx 接请求、可以跑 Lua 程式嘅代理。图中只画报名工具交表，问模型嘅请求照常放行。下面绿色呢条系验收。pytest 直接问本机 Floci，唔会畀同一条延迟规则影响。最下面系同一个测试跑两次嘅设置。先睇写入后超时个参数点传。

**台上**　按一下出查表条路。再按一下，框住写入后超时嗰个值。

**对照**　tests/test_booking.py · test_retry_reserves_one_seat、fault_proxy、persisted_state · tests/openresty/nginx.conf · tests/openresty/booking_fault.lua · [openresty.org](https://openresty.org/en/)

## 第 29 页　pytest 拣嘅超时位置，点传畀 OpenResty？

**14:51–15:35**　页内按 3 下　跟住同一个值，由 pytest 写入设置档，睇到 OpenResty 点拣中写入后超时。

今次要重现嘅系，张表收咗但冇回音。Floci 写完，代理等四秒，工具只等两秒，所以工具话超时。第一步，头先框住嘅参数去到 request.param。pytest 写一个细档，入面得一行 return "timeout-after-commit"，跟住将佢挂入代理容器。第二步，报名工具一发请求去代理，Nginx 配置会先叫 booking_fault 呢段 Lua，正常先继续转发。第三步，Lua 读返个值。呢个模式只会拖住第一次写名单嘅回复。重试照常转交。改测试参数就可以换个位置，报名程式唔使郁。

**台上**　开页只见到 pytest。每按一次，跟一个红框。先由参数写成档，第二下加埋 Nginx 点叫 Lua，最后出 Lua 读返同一个值。下一页先睇另一种，未写入就超时。

**对照**　tests/test_booking.py · 111–113 行写设置，127 行挂入 /faults/fault_mode.lua。 · tests/openresty/nginx.conf · location / · tests/openresty/booking_fault.lua · 1、11 行。略去只拦第一次报名写入嘅条件。

## 第 30 页　情况一　未写入就超时

**15:35–16:08**　页内按 2 下　第一次未写入时，重试要真正登记。分得出边个叫工具再交表。

第一种情况，申请根本未交畀 Floci。工具等两秒都等唔到，就报超时。下面个设置关咗 AWS SDK 自己嘅重试，所以第二次系助手再叫工具。今次代理放行，先至真正用咗一个位。呢个做法听落好合理，但假如第一下已经写咗呢？

**台上**　一按出超时，第二下出重试。指住代码讲工具只试一次。下页先现场跑。

预演或答问用　`uv run --locked demo.py timeouts`　[睇输出](demo-output.md#timeouts)

**对照**　tests/openresty/booking_fault.lua · timeout-before-commit，先等 4 秒，冇转交第一次写入。 · agent_testing_demo/__main__.py · read_timeout=2、total_max_attempts=1 · tests/test_booking.py · test_retry_reserves_one_seat

## 第 31 页　情况二　写完名单先超时

**16:08–17:01**　页内按 3 下　见到第一次已经扣位。错版将重试当新报名，令另一个人冇咗个位。

睇返头先嘅 timeout-after-commit。Lua 先将写入交畀 Floci，确认写入成功先拖住回复四秒。工具只等两秒，所以助手唔知得唔得，再交一次。我喺副本改错一行，令程式当第二次交表系新报名。大家估吓剩几个位？假设得返两个位，咁样扣多一个，下一个排队嘅人本来有位，依家无端端变咗满额。

**台上**　第一下出写入成功，第二下出超时再交。跑 bug，指住 assert 8 == 9。第三下揭晓点解。

现场第 4 段，按 Enter　`uv run --locked demo.py bug`　[睇输出](demo-output.md#bug)

**对照**　tests/openresty/booking_fault.lua · 节录写入后超时一支，略去日志同写入前超时嘅另一支。 · demo.py · bug 在副本将 confirmation_id 换成 call_id。 · presentation/demo-output.md · bug

---

## 第 32 页　点样证明重试成功，又冇扣多一个位？

**17:01–17:13**　直接讲，唔使按键　知道重试之后应该独立验收边啲结果。

有个好简单嘅办法，直头唔畀佢试第二次，咪唔会多扣啰。但如果第一次都未写入，小林点算？我哋要佢可以重试，仲要保住原本嗰张飞。

**台上**　请台下讲出点样先算补救成功。

## 第 33 页　重试时，点认得系同一份报名？

**17:13–18:00**　页内按 2 下　分清调用号同确认号，再数位、查名单、对原回执。

好似打两次电话报名，两通电话有两个通话编号，但你得一份申请。上面个错版用咗通话编号认人，即系每次工具调用嘅编号。等到超时，工具话未知结果，模型再叫一次，个号就变咗，程式当咗新申请。下面改用小林原本嗰个确认号，资料库见到已经有呢单，就读返旧记录。点知真系同一张飞？首次写入成功，OpenResty 会记低个回执号。重试之后用佢、名单同小林张飞一齐对。

**台上**　按一下框出每次都会变嘅调用号。再按一下框出唔变嘅确认号，最后指住底下验收标准。

**对照**　agent_testing_demo/booking.py · BookingStore.reserve、book · demo.py · bug · tests/test_booking.py · test_retry_reserves_one_seat · tests/openresty/booking_fault.lua · saved receipt

## 第 34 页　用返同一条测试，再试写入后超时

**18:00–18:51**　页内按 1 下　故障同输入不变，确认只修正识别申请嘅方式。

头先嗰条测试同超时位置都冇改。第一次写入嗰个号码由代理记低。第二个系小林真正收到嘅回执。你帮我对吓，两行系咪一样？再睇张名单，确认得一笔，九个位。之前同依家都叫过工具两次，所以单靠数调用次数分唔到啱定错。

**台上**　现场先比对同一轮两个编号。按一下显示结果，再指返第 31 页嗰个 8。

现场第 5 段，按 Enter　`uv run --locked demo.py fix`　[睇输出](demo-output.md#fix)

**对照**　tests/test_booking.py · test_retry_reserves_one_seat[timeout-after-commit] · presentation/demo-output.md · bug、fix

## 第 35 页　14 个测试，覆盖咗几多报名代码？

**18:51–19:18**　页内按 1 下　识得解释 100% 嘅范围同分母。

呢度嘅一百巴仙只计我哋自己个 Python 报名应用。九十六条可执行语句，同十二个分支结果都行过。模型本身、Floci、Lua 同测试工具都唔喺分母入面。

**台上**　先讲左边两个分母，再按一下指出报告总数。呢个系预演嘅完整报告。

预演或答问用　`uv run --locked demo.py report`　[睇输出](demo-output.md#report)

**对照**　pyproject.toml · source = ["agent_testing_demo"] · demo.py · report · htmlcov/report/index.html · 14 个测试，含 tests/test_cli.py

---

## 第 36 页　有咗 100% 覆盖率，FDE 点决定呢版交唔交得？

**19:18–19:30**　直接讲，唔使按键　知道今次结果证明到咩，仲要补咩证据。

本机十四个测试都过晒。假如你系主办方，听日要真系开畀几千人用，呢份成绩表够唔够？

**台上**　等一等。请台下讲一件本机仲未试嘅事。

## 第 37 页　客户问「听日开畀几千人用，得唔得？」

**19:30–20:01**　页内按 1 下　区分本机证据同真实环境先至验到嘅事。

今日 Qwen 跟呢句粤语做过一次，唔代表换晒问法同模型都会一样。Floci 验到写入效果，真实 AWS 嘅权限同网络仲要另试。AI 如果加咗一条唔需要嘅入口，或者多叫十次服务，名单都可以完全正确。客户话几千个人一齐用，仲要试埋繁忙时段几耐收到飞。今日呢份本机报告答唔到呢句。

**台上**　两行各讲一个正式环境嘅检查。按一下再加成本同攻击面。

**对照**　tests/test_booking.py · test_model_requests_tool_without_writing、test_retry_reserves_one_seat · 今次只用本机模型同本机 AWS 接口，冇做正式环境测试。

## 第 38 页　仲有 9 个位，点解小林入唔到场？

**20:01–21:08**　页内按 2 下　识得用覆盖率查漏，用测试名追踪，再靠断言验收实际效果。

我依家将读返旧回执嗰行，改成派一个新号。等紧测试嗰阵，顺住呢三行睇。第一，行过晒未？第二，边条测试行过？第三，小林手上张飞，门口张名单认唔认得？两份成绩都系一百分，错版有三个测试捉到个错。开场个电话可以点答？唔好帮小林开张新单。请前台先按原本份申请对名单，核对身份，揾到先补返原本张飞。揾唔到就交畀负责人查，唔好凭手机一句成功就派。呢个版本唔交。将头先个例子留低，AI 下次改代码又跑一次。

**台上**　即场跑 wrong。等紧嗰阵逐行解释。对终端最后两个编号。按一下出两份结果，再按一下答返门口嗰句。三条失败系写入后超时、同时交同一份申请、重开程式。

现场第 6 段，按 Enter　`uv run --locked demo.py wrong`　[睇输出](demo-output.md#wrong)

**对照**　demo.py · wrong_receipt、variant · presentation/demo-output.md · report、wrong · booking.py · 原本 return original_id, False，错版将 original_id 改成 booking_id。

---

## 第 39 页　两个 Agent 一齐交表，点样测会唔会扣多咗？

**21:08–21:18**　直接讲，唔使按键　将原本嘅黑箱测试用喺两个程式一齐报名。

香港站个 Bonus 系同一张订单换一种执行方法。今次我将一前一后嘅两次交表，改为两个助手一齐交，睇吓门口验飞嗰套方法仲用唔用得。

**台上**　时间唔够，可以由第 38 页直接跳到第 47 页。

## 第 40 页　两个请求，究竟系几多份报名？

**21:18–21:39**　页内按 1 下　先分清同一单重交同两个人争位，先可以定预期。

第一行，小林部手机同电脑交咗同一份确认，原本十个位。第二行，小林同阿陈各自确认，今次得返最后一个位。两种情况我都会见到两次请求，但张飞应该点派？

**台上**　先讲上面，再按一下显示下面，畀大家估两边会点。

**对照**　tests/test_booking.py · test_two_processes_submit_the_same_confirmation、test_two_people_compete_for_last_seat

## 第 41 页　两边各自跑，点样先会争到同一个位？

**21:39–22:01**　页内按 1 下　睇得出两个独立程式共享嘅资源系乜。

如果每个助手有自己张表，各自都会以为仲有位。所以今次同一条测试入面开两个程式，畀佢哋同一个表名。开另一条测试先用新表。测试完之后，仍然系 pytest 直接查表。

**台上**　指住两条线汇合嘅地方。按一下先出查表嗰条线。

**对照**　tests/test_booking.py · table、book、test_two_people_compete_for_last_seat

## 第 42 页　pytest 点样一齐交两份申请？

**22:01–22:26**　页内按 2 下　整两次并发请求，沿用同一个公开入口。

开两个工作线程就可以各自跑一条报名指令。submit 两次先至攞结果，程式有机会同时进行。呢度用小林同阿陈两个唔同确认号。我哋唔保证数据库一毫秒都唔差咁收到两份，只验最后有冇超卖。

**台上**　第一次指出两个工作线程，第二次指出两份确认。

**对照**　tests/test_booking.py · test_two_people_compete_for_last_seat，略去类型同余位设为 1 嘅准备步骤。

## 第 43 页　点样保证登记同扣位一齐成功？

**22:26–22:47**　页内按 2 下　明白写入条件点样限制重复报名同超卖。

登记同扣位放入同一次 TransactWriteItems。喺 Python 先查到仲有位，唔保证写入嗰下仲有。登记嗰阵，呢个确认号要未用过。扣位嗰阵，剩低至少一个位先得。我将两样放入同一宗交易，任何一样唔得，就两样都唔做。

**台上**　按一下解释认单，第二下解释余位，唔使观众背语法。

**对照**　agent_testing_demo/booking.py · BookingStore.reserve、transact_write_items，两个 ConditionExpression 节录。略去表名、写入项目、扣减表达式同常数 :one = 1。

## 第 44 页　第二次写唔到，应该派飞定拒绝？

**22:47–23:13**　页内按 1 下　同样写唔入，按查到嘅记录决定交返旧飞定拒绝。

资料库唔接受第二次写入，唔代表小林一定报唔到。如果查到同一个确认号已经有张飞，照畀返佢，唔再扣。相反，两个人争一位，迟咗嗰个揾唔到自己份申请，就唔可以攞咗人哋张飞。

**台上**　先行上面，再按一下出下面。同一个确认号先可以攞原本张飞。

**对照**　agent_testing_demo/booking.py · TransactionCanceledException 后用 ConsistentRead 查返同一份确认。

## 第 45 页　点验收两个程式嘅结果？

**23:13–23:37**　页内按 1 下　可以自己写出两个并发情况嘅验收要求。

同一份确认重交，小林两边都要攞到同一个号，名单得一笔。得返一个位，两个人申请，边个先到都得，但只可以一个成功。睇埋名单，个号要属于成功嗰位。

**台上**　按一下框出相同嘅报名笔数。再问观众，净系数到一笔够唔够？

**对照**　tests/test_booking.py · 两条并发测试最后都用 persisted_state 核对编号、笔数同余位。

## 第 46 页　两个助手一齐报名

**23:37–24:19**　页内按 1 下　现场用两个真实程式验证并发时嘅业务结果。

我唔估计边个助手行得快，亦唔写死小林一定赢。第一个测试只要求一个人成功，一个人被拒，唔可以有负数位。第二个测试就要见到同一个编号。两条都系由同一个入口报名，再独立查表。

**台上**　切去终端。先指住 1 人被拒，再指住同一个编号，返嚟按一下。

现场第 7 段，按 Enter　`uv run --locked demo.py race`　[睇输出](demo-output.md#race)

**对照**　presentation/demo-output.md · race · tests/test_booking.py · test_two_people_compete_for_last_seat、test_two_processes_submit_the_same_confirmation

## 第 47 页　Q&A

**24:19–24:38**　直接讲，唔使按键　听众将同一套方法用返喺自己嘅工作。

你返到公司，揾一样做两次就会出事嘅嘢。譬如派优惠券，按完等唔到，用户再按多次。你会查边张表，点知冇派多咗？就算个程式入面冇 Agent，只系用 AI 写代码，一样可以由入口试到结果。

**台上**　先等观众畀一个例子。下页系代码同练习，可以留喺画面答问。

## 第 48 页　下次 AI 改完代码，点知旧问题冇返嚟？

**24:38–25:00**　直接讲，唔使按键　识得将现场问题写成下次交付前可以再跑嘅测试。

如果你将测试绑实旧函数名，只系改名，测试都要跟住改。今次由报名入口验收，我改咗写入方法个名，十四个测试照过，一行测试都冇改。报名助手只系个例子。下次叫 AI 改代码之前，你试吓先讲清楚，有咩结果一定要保持一样。多谢大家。

**台上**　现阶段仓库系私人，唔好请台下即刻下载。获权限之后，可以跟 README 嘅步骤准备。

预演或答问用　`uv run --locked demo.py refactor`　[睇输出](demo-output.md#refactor)

**对照**　[github.com](https://github.com/alex-au-922/agent-e2e-testing-with-pytest) · README.md · 安装同准备步骤 · demo.py · refactor
