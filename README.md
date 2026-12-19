# 用 AI 写代码，还是要测端到端

AWS Community Day 广州 · Alex Au · Hong Kong Python User Group

[下载 PDF](presentation/agent-e2e-guangzhou.pdf) · [下载 PowerPoint](presentation/agent-e2e-guangzhou.pptx) · [本地运行结果](presentation/demo-output.md) · [测试用例](tests/README.md) · [其他语言如何收集覆盖率](presentation/coverage.md) · [素材来源](presentation/NOTICE.md)

**AI 一天改五次代码，小团队就要手动验收五次吗？** 和客户谈需求时，先把验收标准说清楚。把反复要做的检查写成测试，每次修改都能在本机重跑。即使你做的是普通网站，这个流程也适用。

小林只确认了一次报名。系统已经登记成功，回复却超时了。助手再提交一次，会多扣一个名额吗？测试从 Lambda 入口提交申请，独立查询 DynamoDB 名单，再核对用户拿到的票。

- 原来有 10 个名额。重试后应剩 9 个，名单上只有一条报名。
- 小林收到的票号必须与首次登记的票号一致。同一张票只能入场一次。
- 入场前退票可以恢复一个名额。重复退票不能多退，验票与退票不能同时成功。

## 运行整套测试

启动 Docker，在项目根目录执行一次即可。pytest 会逐项显示测试名和结果，无需选择场景或等待键盘输入。

```sh
mise run test
```

首次使用请先安装 [mise](https://mise.jdx.dev/) 并启动本机 Docker。克隆后检查 `mise.toml`，再安装锁定的 Python 环境和依赖。

```sh
git clone https://github.com/alex-au-922/agent-e2e-testing-with-pytest.git
cd agent-e2e-testing-with-pytest
mise trust
mise install
mise run init
```

第一次运行需要联网下载依赖、镜像和约 1.83 GB 的 [Qwen3 1.7B Q8_0](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF)。权重经 SHA-256 校验后缓存在 `~/.cache/hkpug-agent-e2e/`。Floci 通过本机 Docker socket 创建 Lambda 容器，请在可信开发环境中运行。测试使用本地凭据，无需 AWS 账号或模型密钥。

## 从一份报名申请读懂代码

1. 调用方给这份已确认的申请分配一个稳定的 `confirmation_id`，重试时沿用同一个值。[请求模型](src/models.py) 区分报名、验票和退票。[Lambda](src/handler.py) 只在报名时调用模型。
2. [Strands 助手](src/agent.py) 只提供一个 `reserve` 工具。每次执行工具都会记下一个 `toolUseId`。如果模型只回复文字，工具没执行，程序就停止，不写名单。
3. [报名存储](src/booking.py) 用 `booking#<confirmation_id>` 作为键，把新增报名和扣减名额放进同一笔 DynamoDB 事务。只有申请尚未登记且还有名额时才能成功。相同的有效申请重试时，返回第一次保存的 `booking_id`，也就是票号。
4. [超时测试](tests/test_recovery.py) 用 OpenResty 和 Lua 控制延迟。第一次请求可以在写入前被拦下，也可以等写入成功后再延迟回复。程序只给助手一次重试机会。再次超时就把错误交给调用方。
5. [验票与退票](tests/test_tickets.py) 使用确认号、票号和门票状态。两种操作都要求门票尚未使用。退票时，取消报名和恢复名额必须一起完成。

确认号标识一份申请，工具调用编号标识一次尝试，票号标识报名成功后的凭证。**这套规则保证同一份申请只占一个名额。** 如果客户还要求每个人只能报名一次，需要另外约定如何识别报名人。

## 如何分清模型建议和实际结果

[模型测试](tests/test_model.py) 通过 Floci 的 Bedrock 接口调用由 llama.cpp 运行的本地 Qwen。它检查确认报名时有没有请求调用 `reserve`，咨询时有没有只返回文字。这个测试不执行工具，名单应保持为空。

[纯文字对照测试](tests/test_stub.py) 有意把该用例的 Bedrock 地址指向另一个没有配置模型代理的 Floci。它用默认文字响应来验证应用遇到缺失工具调用时会返回 `BookingNotCompleted`，且不会扣名额。这个结果不能用来评价 Qwen 的判断能力。

## 怎么查漏测的代码

完整测试结束后打开 `output/htmlcov/index.html`，选择 `src/booking.py`。点击 `return original_id` 旁边的 `3 ctx`，可查看写入后超时、切换 Lambda 和并发提交这三个测试。数字统计不同的测试名，不代表执行次数。机器可读结果在 `output/coverage.json` 和 `output/junit.xml`。

本地结果覆盖服务入口、数据库写入和验票规则。正式上线前，仍需验证真实 AWS 环境的权限和网络、生产模型的表现、客户端操作和高并发下的表现。
