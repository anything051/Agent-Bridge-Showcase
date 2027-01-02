# Agent Bridge

**Turn your AI tools into a software engineering team.**

[简体中文](README.zh-CN.md) · [Quickstart](#try-it-locally) · [Protocol](docs/protocol.md) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md)

[![CI](https://github.com/anything051/AgentBridge/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/anything051/AgentBridge/actions/workflows/tests.yml) [![Preview](https://img.shields.io/badge/v0.1.0-preview-00796b)](https://github.com/anything051/AgentBridge/releases/tag/v0.1.0-preview) [![License](https://img.shields.io/badge/license-Apache--2.0-254459)](LICENSE)

**Your best model can design the system without reviewing every typo.** Let a cloud agent manage the backlog, use a local coding tool for everyday changes, and bring your reasoning model back for milestones.

Instead of pasting a plan into one chat and test results back into another, hand off a Git ticket. Open it in a fresh session to see what changed, which commit passed its checks, and who acts next.

[![Example AI team and a ticket moving through development, technical review, rework and owner confirmation](docs/team-en.gif)](https://github.com/anything051/AgentBridge/raw/refs/heads/main/docs/team-en.mp4)

**[Watch the 40-second tour](https://github.com/anything051/AgentBridge/raw/refs/heads/main/docs/team-en.mp4)** · [Try a review](#try-it-locally) · [Choose a team](#choose-your-team) · [GoalPilot case study](#inside-goalpilot)

*The film uses a mock coding worker and scripted PM decisions. The worktrees, commits, checks and review actions are real, captured in temporary repositories. The board currently uses Chinese labels.*

## Choose your team

| What you already have | Who does what | Technical review |
| --- | --- | --- |
| One coding CLI and your own judgment | You write tickets and check the diff. The CLI edits files and the runner tests them. | **Lite** · PM and owner only after self-test |
| A cloud agent, a coding CLI and a limited reasoning budget | The cloud agent manages tickets. The coding CLI handles routine work. Your strongest model reviews integration milestones. | **Balanced** · milestones only |
| A change that needs close scrutiny | Have a technical reviewer check every revision after the PM. | **Strict** · every ticket |

These are role suggestions. You configure each tool separately. [Role prompts](prompts/) and a [private Git mailbox](docs/protocol.md) let a Git-capable agent or a human participate. Cloud agents need their own wake-up mechanism. The Codex CLI and Claude Code adapters have stub tests. Live provider runs and unattended cloud handoffs remain experimental.

## Try it locally

Use Python 3.11+ and Git 2.28+ on macOS or Linux. No API key or Python packages required for the demo.

```sh
git clone https://github.com/anything051/AgentBridge.git
cd AgentBridge
python3 bridge.py demo --reviewer tech --port 18765
```

Open **[the local board](http://127.0.0.1:18765)** and select **APP-1**. The demo starts at technical review.

1. Look at the commit and the PM's review. Choose **退修** (return), give a reason and enter the session token from your terminal.
2. Watch APP-1 move back to development. The old decision stays visible. In the full tour the worker submits a revision, which needs its own review.
3. Restart the demo and choose **通过** (accept) to see the owner confirmation stage. The dashboard never merges code.

Ctrl+C removes the temporary workspace. Omit `--reviewer tech` for a read-only board.

## What survives a handoff?

| When this happens | What the next person sees |
| --- | --- |
| You close the planning chat | A ticket with a brief, base commit, comments and review history after Git sync. |
| A reviewer approved A, then the developer submitted B | The approval stays on A. B goes back through PM review. |
| The remote goes offline after tests pass | With branch publishing enabled, the next tick retries the same commit. No second generation. |

Git sync, queue polling and commit checks run locally without model calls. The runner uses one worktree per ticket and polls serially. Use one trusted worker host per workspace. See [commands and recovery](docs/protocol.md).

## Connect a project

Read [the trust model](SECURITY.md) first. Use one trusted working group, one
dedicated private mailbox and one clean product clone per workspace.

> **Warning:** before committing, the runner scans staged file contents for
> known secret patterns and blocks on a match (fail-closed). This pattern
> scan cannot catch every secret — encoded, split or novel-format credentials
> can still pass, especially once `push=true`. Keep credentials out of the
> worktree entirely; see [SECURITY.md](SECURITY.md) for scope and limits.

```sh
python3 bridge.py init
# Edit .bridge/bridge.toml using bridge.example.toml as a reference.
python3 bridge.py doctor
python3 bridge.py add APP-10 "Document the offline example and its expected output" --milestone
python3 bridge.py list
python3 bridge.py start
```

The server alone does not launch models. When ready, run
`python3 bridge.py run APP-10` from another terminal. It can incur provider charges.
See the [operator guide](docs/protocol.md) for Git synchronization, CLI adapters,
approval commands, unattended polling and recovery.

| Component | Preview status |
| --- | --- |
| Mock worker, local Git, approvals, retry | Exercised with temporary repositories |
| Codex CLI / Claude Code | Experimental adapters tested with stubs. Live provider runs pending |
| Muse or another cloud PM | Role prompt and Git handoff. No bundled hosted connector |
| Team isolation | Trusted writers only. No multi-tenant identity service |
| Worker scheduling | One serial poller per workspace. Parallel scheduling is future work |

## Inside GoalPilot

While building [GoalPilot](https://github.com/anything051/GoalPilot-Showcase), we used Muse to coordinate tickets, a local coding agent for implementation and Codex for architecture and milestone decisions. The diagram documents that team's policies, including an
earlier approval path. Its examples are synthetic. The public preview implements
a smaller configurable workflow.

[![GoalPilot roles, decision gates and rework paths](docs/goalpilot-flow.svg)](docs/goalpilot-flow.svg)

[Two-project board demo](docs/demo.mp4) · [Interactive map](goalpilot.html) · [Case study](docs/showcase.zh-CN.md) · [Original sample evaluation](docs/evaluation.md)

## Build with us

**Which two tools would you like to connect?** [Share an example](https://github.com/anything051/AgentBridge/issues) or contribute a CLI adapter with a mock test.
See [contributing](CONTRIBUTING.md), [roadmap](docs/roadmap.md) and the
[role prompts](prompts/). Licensed under [Apache-2.0](LICENSE).
