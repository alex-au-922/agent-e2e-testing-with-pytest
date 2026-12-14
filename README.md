# 用 AI 写代码，还是要测端到端

**小林只确认了一次报名。页面一直没回音，助手又试了一次。原来 10 个空位，现在应该剩几个？**

这是 Alex Au 在 AWS Community Day 广州站的本地演示。你可以不看实现，先把自己当成验票员。收到一张回执后，查报名表，应该只多一笔，空位应该剩 9 个，回执上的编号应该在表里找得到。

## 第一次运行

需要 [Docker](https://www.docker.com/products/docker-desktop/) 和 [uv](https://docs.astral.sh/uv/)。启动 Docker。仓库目前为私有，以下命令需要 GitHub 访问权限。已有本地副本可以在仓库目录执行 `git pull --ff-only`。

```sh
git clone https://github.com/alex-au-922/agent-e2e-testing-with-pytest.git
cd agent-e2e-testing-with-pytest
uv sync --locked --python 3.14
uv run --locked demo.py book
```

首次运行需要联网下载依赖和镜像，建议先跑一次完整测试。项目固定使用 Python 3.14。无需 AWS 账号、模型密钥、手工建表或配置开关。演示会向本机 Docker 请求创建和清理容器。请使用本机 Docker，不要把示例的命令行程序接入生产环境。

## 亲眼看一次失败

按顺序分开运行下面两条命令。第一条会故意失败并返回退出码 1，第二条应该通过。

```sh
uv run --locked demo.py bug
uv run --locked demo.py fix
```

两次都是同一个 pytest 用例。第一次写入后，OpenResty 等到 Floci 返回成功，再把回执拖住。客户端只等 2 秒。助手重试时，如果拿**每次工具调用**的编号来认这件事，重试就变成了新报名。改用**用户确认**时已经分配的编号，第二次就能读回第一次的回执。

| 现场观察 | 错版 `bug` | 修正版 `fix` |
| --- | --- | --- |
| 用户确认 / 工具执行 | 1 次 / 2 次 | 1 次 / 2 次 |
| 名单 / 剩余名额 | 2 笔 / 8 个 | 1 笔 / 9 个 |
| 第一次写入与重试的回执编号 | 不同 | 相同 |
| pytest | `assert 8 == 9` | `1 passed` |

`demo.py` 只负责选用例和运行命令。`bug`、`wrong` 和 `refactor` 把应用和原测试复制到临时目录，先打印改了哪一行，再跑测试。它们不改当前目录，也不会把失败改成通过。

## 逐段重跑

以下每一行都可以独立运行。表中只有 `bug` 和 `wrong` 应该以失败结束。输出中的回执编号每次都会变化。

| 命令 | 观察什么 |
| --- | --- |
| `uv run --locked demo.py book` | 用报名命令报一位，回执与独立查表的编号相同 |
| `uv run --locked demo.py words` | 模型只说成功却没调用工具，应用拒绝发回执，空位仍是 10 个 |
| `uv run --locked demo.py bug` | 一次确认被扣两位，同一条验收规则报错 |
| `uv run --locked demo.py fix` | 在同样的网络故障下重试，保留原编号 |
| `uv run --locked demo.py timeouts` | 写入前拦住请求、写入后拖住回执，各跑一次，最终都剩 9 个位 |
| `uv run --locked demo.py restart` | 写完就退出，新进程重取原回执。打开 [恢复测试报告](htmlcov/restart/index.html) |
| `uv run --locked demo.py report` | 跑全套测试并检查语句和分支覆盖率。打开 [全套报告](htmlcov/report/index.html) |
| `uv run --locked demo.py wrong` | 故意派错回执。覆盖率仍有 100%，3 个用例失败。打开 [错版报告](htmlcov/wrong/index.html) |
| `uv run --locked demo.py race` | 两个人争最后一席，只有一人成功。同一份确认并发提交两次，只留一笔 |
| `uv run --locked demo.py refactor` | 只改内部写入方法的名字和调用点，21 个用例原样重跑 |

报告由本地命令生成，GitHub 页面不托管这些文件。运行 `restart` 或 `report` 会清理上次的原始覆盖数据，两个 HTML 目录分别保留。请按顺序执行，不要让几轮覆盖采集共享同一个工作目录。

## 测试怎样跑

```text
pytest  ──启动真实命令──▶  Strands Agent  ──调用──▶  报名工具
  │                          ↕                         │ boto3
  │                   ScriptedModel                    ▼
  │                  固定模型下一步             OpenResty（仅超时用例）
  │                                                   │
  └────────────直接查表，绕过故障代理─────────────▶  Floci / DynamoDB
```

- [测试入口](tests/test_booking.py)用 Testcontainers 建立网络并启动 Floci，每个用例有自己的表。测试用独立的 boto3 客户端读取结果。测试结束释放资源。
- [报名命令](agent_testing_demo/__main__.py)先用 Pydantic 校验参数。[应用](agent_testing_demo/booking.py)把确认号保留在工具外，Strands 只拿到一个报名工具。新增报名和扣位放在同一笔有条件的事务里。遇到冲突要读到原记录才会返回旧编号。
- [ScriptedModel](agent_testing_demo/scripted_model.py)按预设发起报名。工具报告结果未知才再试一次。Strands 的工具调度、Python 工具、boto3 和本机 HTTP 请求实际执行，模型没有访问云端。
- [OpenResty 规则](tests/openresty/booking_fault.lua)只拦第一笔交易。写入前直接等 4 秒，写入后先等数据库成功再延迟。SDK 一次请求只尝试一次，读超时为 2 秒。写入后超时的用例还会核对代理记下的首次写入编号。
- 另一种故障由演示命令的 `--crash-after-commit` 触发。写完立即退出，pytest 查表后用同一份确认启动全新进程。退出码 75 是这个例子的约定。
- `words` 直接从 Python 接口注入一个只会回答的模型。并发用例启动两个独立命令，验证最终状态，不保证两个数据包在同一时刻到达。

## 代码跑过，结果也对吗？

```sh
uv run --locked pytest -q
uv run --locked demo.py report
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
```

本地实测 21 个用例，包括 10 个命令行端到端用例和 11 个 Python 接口用例。报告统计 `agent_testing_demo/` 下的 Python 应用和脚本模型。120 条可执行语句、24 个分支结果全部跑过。报告显示的排除行位于类型检查块附近。测试代码、演示启动脚本、Lua、第三方库和云服务不计入分母。

外层 `coverage run -m pytest` 记录直接调用的 Python 接口。pytest 的 `book()` 另用 `coverage run --context` 启动每个报名命令，附上本次测试名。配置里的 `parallel = true` 让进程各自保存，`patch = ["_exit"]` 在演示主动调用 `os._exit` 前保存数据。运行 `coverage combine` 后，`coverage html --show-contexts` 把测试名带到报告里。打开 `booking.py`，找到 `os._exit(CRASH_EXIT_CODE)`，点右侧的 `1 ctx` 即可看到恢复用例。这个办法不保证断电或强制杀进程时仍能保存。

`wrong` 重用相同的 21 个用例，保留数据库里的旧编号，却把刚生成的新编号当成回执。写后超时、重复提交、进程恢复都能抓到这一个错误。两版覆盖率相同。

## 换成你的应用

选一个按两次会出事的操作。先写下允许发生几次、要收到什么、到哪里独立核对。让请求在操作生效之后收不到回音，再从用户能用的入口重试。内部函数重命名，这条规则仍然成立。

本机演示固定了模型动作，并且假设确认已经授权。真实模型会不会选择重试、真实 AWS 的权限与事务行为、延迟和费用都需要另行验证。
