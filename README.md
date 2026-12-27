# Agent Bridge · 多智能体异步协作与软件交付系统

**Multi-Agent Software Delivery System**

## GoalPilot 实例 · 团队架构与审批流程

[打开高清架构图](docs/goalpilot-flow.svg) · [下载交互图，保存后用浏览器打开](https://github.com/anything051/Agent-Bridge-Showcase/raw/refs/heads/main/goalpilot.html) · [观看流程演示](https://github.com/anything051/Agent-Bridge-Showcase/raw/refs/heads/main/docs/goalpilot.mp4) · [GoalPilot 公开项目](https://github.com/anything051/GoalPilot-Showcase)

[![GoalPilot 团队协作架构。负责人授权项目经理和技术负责人，日常卡与集成卡在初审后分流，退修回到开发。](docs/goalpilot-flow.svg)](docs/goalpilot-flow.svg)

**读图方法**　上半图展示协作关系。下半图从左到右读，初审后按卡的类型分流。绿色为共用步骤与日常交付，蓝色为集成里程碑追加的两关，橙色虚线表示退修。

| 示例卡 | 交接与审批路径 | 完成条件 |
| --- | --- | --- |
| D1 · 日常开发 | 项目经理派卡 → Jarvis 开发自测 → Runner 送审 → 项目经理初审 → 合并报备 | 测试与初审通过，核对合并结果 |
| M1 · 集成里程碑 | 同日常卡至初审 → DSH 独立复核 → Codex 技术验收 → 合并报备 | 同一基准和候选的独立报告与技术通过均已具备 |
| R1 · 退修 | 初审退回 → Jarvis 修订 → Runner 重新送审 → 重新初审 | 新候选按原卡类型重新核证，旧版批准失效 |
| E1 · 评测 | 项目经理签发 → 评测员执行 → 回传证据 → 项目经理归档分流 | 问题转修复卡，评测卡不合并产品代码 |
| A1 · 方案建议 | 项目经理提出需求 → 按需征询 AG、dot → Codex 评估技术取舍 | 采纳项转开发卡，顾问没有签字权 |
| H1 · 历史里程碑 | 独立复核 → 技术验收 → 负责人逐版批准 → 合并 | 仅说明精简前的审批差异 |

第七阶段由负责人事先授权范围内的合并。对外发布、扩权和最终结项仍由负责人单独决定。流程取自项目协作规则，卡号、进度与版本均为合成示例。图中的 Runner 只执行授权操作。

## 多项目交付看板

一张任务卡可能同时带着旧版本的批准、新版本的退修和延迟到达的回执。这个可运行的只读看板演示如何按候选版本归集证据，定位任务停在哪一步，并解释下一位处理者要做什么。

[观看 34 秒操作录像](https://github.com/anything051/Agent-Bridge-Showcase/raw/refs/heads/main/docs/demo.mp4) · [评测结果](docs/evaluation.md) · [本地部署](#本地部署) · [版本判定源码](flow.py)

![两个虚构项目的任务流转和版本证据](docs/preview.png)

## 本地部署

使用 Python 3.14 标准库，无需令牌、数据库、其他仓库或外部服务。

```bash
git clone https://github.com/anything051/Agent-Bridge-Showcase.git
cd Agent-Bridge-Showcase
python3 -B server.py
```

打开 [本地看板](http://127.0.0.1:8792)，按 Ctrl+C 停止。端口被占用时可运行 `python3 -B server.py 8892`。仅绑定 127.0.0.1。

点击顶栏 **GoalPilot 分工与审批**，或打开 [本地交互图](http://127.0.0.1:8792/goalpilot.html)。选择任务卡联动角色和路径，点击节点查看依据。收起架构图可查看紧凑角色表。

1. 点 **OR-04**，查看技术退修如何回到开发自测。
2. 点 **OR-05**，检查旧候选的通过记录为何无法推进新版本。
3. 切到 **Lumen**，点 **LU-02** 查看同一时刻的冲突回执。系统将其标为待核对，在起点展示，保留原证据。
4. 切回全部项目，刷新页面，检查筛选与选卡是否恢复。

## 看板数据架构

```mermaid
flowchart LR
  F[内存合成样例] --> I[任务 ID 与候选版本]
  I --> V[过滤旧版本回执]
  V --> T[按阶段取最新证据]
  T --> Q{冲突或退修}
  Q -->|冲突| C[待核对]
  Q -->|退修| B[开发自测]
  Q -->|一致| G[定位首个未通过环节]
  G --> A[只读快照 API]
  B --> A
  C --> A
  A --> UI[项目筛选与证据明细]
  UI --> L[浏览器保存选择]
```

| 组件 | 公开版职责 |
| --- | --- |
| [flow.py](flow.py) | 从交付看板中提取的版本匹配、时间归一、退修与冲突判断，配合精简流程展示 |
| [server.py](server.py) | 构造十张虚构任务卡，仅提供首页和只读快照 |
| [index.html](index.html) | 面向展示重做的六列看板、项目筛选、版本证据和刷新恢复 |

## 数据边界

公开仓展示交付系统中的状态判定与可视化。Orbit、Lumen 及全部版本号、回执和时间均由样例生成。GoalPilot 案例仅公开角色职能与流程规则。看板没有真实任务目录、成员个人身份、团队通信、执行日志、凭据、工作进程或写入接口。刷新只重读合成快照。浏览器只保留选中的项目与卡片编号。
