# Agent Bridge

**把手里零散的 AI 工具，组建成一支软件工程团队。**

[English](README.md) · [操作与协议](docs/protocol.md) · [架构与审批图](docs/goalpilot-flow.svg) · [参与开发](CONTRIBUTING.md)

[![CI](https://github.com/anything051/AgentBridge/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/anything051/AgentBridge/actions/workflows/tests.yml) [![Preview](https://img.shields.io/badge/v0.1.0-preview-00796b)](https://github.com/anything051/AgentBridge/releases/tag/v0.1.0-preview) [![License](https://img.shields.io/badge/license-Apache--2.0-254459)](LICENSE)

**改一行文档和改一个核心接口，值得用同样的模型、走同样的审查流程吗？**

做 [GoalPilot](https://github.com/anything051/GoalPilot-Showcase) 时，我们让 Muse 负责拆任务、跟进度和初审，本地编码工具负责实现，Codex 定架构，在关键里程碑回来验收。

以前，我把方案复制给编码助手，再把测试结果粘回去请另一个模型审。现在，几个工具通过 Agent Bridge 在 Git 里交接同一张任务卡。第二天打开看板，就能看到**代码改到了哪一版、谁审过、下一步轮到谁**。

[![团队分工及任务退修、重新验收与负责人确认](docs/team-zh.gif)](https://github.com/anything051/AgentBridge/raw/refs/heads/main/docs/team-zh.mp4)

**[看 40 秒演示](https://github.com/anything051/AgentBridge/raw/refs/heads/main/docs/team-zh.mp4)** · [试一次退修](#试一次退修) · [角色提示词](prompts/) · [GoalPilot 实例](#我们怎么用它开发-goalpilot)

*视频使用合成任务，编码工具与项目经理由脚本模拟。独立工作树、Git 提交、本地检查和看板审批均在临时仓库实际执行。*

## 你手里的工具能怎么搭？

| 现有资源 | 建议分工 | 技术验收 |
| --- | --- | --- |
| 一款编码工具，自己把关 | 你写卡并初审，编码工具改文件，本地 Runner 跑测试 | **Lite** · 免额外技术验收 |
| 云端助手、本地编码工具，强模型额度有限 | 云端助手管任务，本地工具做日常开发，强模型定接口、看关键改动 | **Balanced** · 只审里程碑 |
| 关键模块要逐项把关 | 项目经理先核对需求和证据，技术负责人再核对每次提交 | **Strict** · 每张卡都审 |

三种策略都保留开发自检、项目经理初审和负责人确认。队列轮询、Git 同步和版本比对由程序完成，不调用模型。各工具由你分别配置。云端助手需要自行具备 Git 访问和唤醒能力，也可由人操作。[角色提示词](prompts/)可以直接用来约定分工。

**预览版边界**　公开版每个工作区使用一个串行轮询器。Codex CLI 和 Claude Code 适配器目前用替身程序验证，真实模型端到端运行、云端项目经理全程无人值守仍待验证。

## 试一次退修

macOS 或 Linux，Python 3.11+，Git 2.28+。本地演示不用 API Key，也不用安装 Python 第三方包。

```sh
git clone https://github.com/anything051/AgentBridge.git
cd AgentBridge
python3 bridge.py demo --reviewer tech --port 18765
```

打开 **[本地看板](http://127.0.0.1:18765)**，点 **APP-1**。快速演示从第一次技术验收开始。

1. 看一眼当前版本和初审记录。点「退修」，写下原因，输入终端显示的本次审批令牌。
2. 卡片回到开发列，原来的初审记录仍在。视频后半段展示了继续提交修订后，新版本如何重新送审。
3. 重新启动演示，改点「通过」。卡片会进入负责人确认，看板不会直接合并代码。

按 Ctrl+C 退出并清理临时工作区。只想看流程，可以去掉 `--reviewer tech`，保持默认只读。

## 交接时，三个容易出错的地方

| 现场 | Agent Bridge 怎样处理 |
| --- | --- |
| 换了新对话，还得重新讲一遍？ | 同步 Git 后，接手者可以直接看卡上写明的需求、基准版本、留言和审查记录。 |
| 昨天通过了，今天改完还能沿用吗？ | A 版的通过只对 A 有效。交付 B 版后，先回到项目经理初审。 |
| 测试过了，推送时断网，要让模型重写吗？ | 开启分支推送后，Runner 保留原提交。下一轮补推同一个 SHA，无需重新生成代码。 |

## 我们怎么用它开发 GoalPilot

私有团队按任务类型分工。日常改动和阶段里程碑采用不同的审查路径，设计顾问按需参与。图中保留了历史流程，任务和版本均为合成示例。上面的三种策略是公开版提供的简化选择。

[![GoalPilot 人员架构、审批分流和退修路径](docs/goalpilot-flow.svg)](docs/goalpilot-flow.svg)

[双项目只读看板](docs/demo.mp4) · [分工与审批案例](docs/showcase.zh-CN.md) · [交互图](goalpilot.html)

## 真实项目

先阅读[安全边界](SECURITY.md)。使用专用低权限账号、可信项目的独立干净克隆和私有通信仓。工作树只隔离文件修改，不能隔离系统权限。模型调用可能收费。

> **警告：** 提交前 runner 会扫描暂存文件内容中的已知密钥模式，命中即阻断（fail-closed）。模式扫描抓不全所有密钥——编码、拆分或新格式的凭据仍可能漏过，尤其在 `push=true` 时。凭据不要放进工作树；范围与局限见 [SECURITY.md](SECURITY.md)。

```sh
python3 bridge.py init
# 编辑 .bridge/bridge.toml，指定本地产品仓、CLI 绝对路径和可信测试参数
python3 bridge.py doctor
python3 bridge.py add APP-10 "给离线示例补充使用说明和预期输出" --milestone
python3 bridge.py start
```

另开终端执行 `python3 bridge.py run APP-10` 才会调用配置的编码工具。默认不自动推送、不轮询执行、不开放面板写入。每个工作区对应一个产品仓，可用不同的卡号前缀按项目分组。当前采用单个串行轮询器。

详见[通信与操作指南](docs/protocol.md)。

**你最想让哪两个工具互相接手？** 欢迎[说说你的组合](https://github.com/anything051/AgentBridge/issues)，或[贡献适配器、翻译和测试案例](CONTRIBUTING.md)。采用 [Apache-2.0](LICENSE) 许可证。
