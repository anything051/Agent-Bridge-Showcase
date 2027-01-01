# Agent Bridge

**把手里零散的 AI 工具，组建成一支软件工程团队。**

[English](README.md) · [操作与协议](docs/protocol.md) · [架构与审批图](docs/goalpilot-flow.svg) · [参与开发](CONTRIBUTING.md)

[![CI](https://github.com/anything051/AgentBridge/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/anything051/AgentBridge/actions/workflows/tests.yml) [![Preview](https://img.shields.io/badge/v0.1.0-preview-00796b)](https://github.com/anything051/AgentBridge/releases/tag/v0.1.0-preview) [![License](https://img.shields.io/badge/license-Apache--2.0-254459)](LICENSE)

云端智能体拆解需求，本地编码工具实现，技术负责人按提交版本验收。换工具、关对话后，下一位接手者仍能从 Git 找到任务、改动和审批记录。

[![任务从开发、初审、技术退修到重新送审和负责人确认](docs/workflow.gif)](https://github.com/anything051/AgentBridge/raw/refs/heads/main/docs/preview-tour.mp4)

**[观看 39 秒完整演示](https://github.com/anything051/AgentBridge/raw/refs/heads/main/docs/preview-tour.mp4)** · [双项目看板](docs/demo.mp4) · [GoalPilot 协作案例](docs/showcase.zh-CN.md)

视频使用合成任务、模拟编码器和脚本化初审。Git 提交、本地测试和看板审批在临时工作区中实际执行。下面的快速演示从第一次技术验收开始。

## 先看一张卡走到哪里

在 macOS 或 Linux 上准备 Python 3.11+ 和 Git 2.28+。在终端运行以下命令。

```sh
git clone https://github.com/anything051/AgentBridge.git
cd AgentBridge
python3 bridge.py demo
```

打开 [本地看板](http://127.0.0.1:8765)，点 **APP-1** 查看当前版本、自测和模拟初审。点 **APP-2** 查看待执行任务。这个演示创建临时 Git 仓库、独立工作树、真实提交和测试，编码与项目经理由脚本模拟。无需密钥，不调用模型。按 Ctrl+C 清理临时工作区。

要体验审批，先退出上一个演示，再运行

```sh
python3 bridge.py demo --reviewer tech
```

选择 APP-1，点击通过或退修，输入终端显示的会话令牌。通过后进入负责人确认，退修则回到开发。看板不执行合并。

[34 秒演示](docs/demo.mp4) · [GoalPilot 分工与历史流程](docs/showcase.zh-CN.md) · [交互图](goalpilot.html)

## 如何搭建自己的团队

| 角色 | 职责 | 接入方式 |
| --- | --- | --- |
| 架构师 | 确定接口、约束、里程碑 | 高能力模型与架构提示词 |
| 项目经理 | 拆任务、定范围、审查交付 | Muse 等具有 Git 能力的智能体或人工操作 |
| 执行者 | 编码、自检、修订 | 本地 Codex CLI 或 Claude Code 试验适配器 |
| Runner | 认领、创建工作树、提交、运行指定测试、补推 | Python 程序 |
| 技术负责人 | 核对版本、证据与风险 | 按策略参与验收 |
| 负责人 | 授权、确认及外部合并 | 本地操作和 Git 托管平台 |

[角色提示词](prompts/) 可复制给自己的工具。云端工具需要自行具备 Git 读写与唤醒能力。两个编码接口已用替身程序测试，尚未验证真实模型调用。

| 策略 | 技术负责人参与范围 |
| --- | --- |
| lite | 跳过技术验收 |
| balanced（默认） | 仅标为里程碑的卡 |
| strict | 每张卡 |

三种策略都保留执行自检、项目经理审查与负责人确认。退修产生新提交后，旧版本的审批只作历史记录。断网补推复用测试过的提交，不重复调用模型。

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

详见[通信与操作指南](docs/protocol.md)。欢迎提交新适配器、翻译和可复现的失败案例。采用 [Apache-2.0](LICENSE) 许可证。
