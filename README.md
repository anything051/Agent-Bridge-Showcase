# Agent Bridge

**Turn your AI tools into a software engineering team.**

[简体中文](README.zh-CN.md) · [Quickstart](#try-it-locally) · [Protocol](docs/protocol.md) · [Contribute](CONTRIBUTING.md) · [Security](SECURITY.md)

Let a planning agent write tickets, a local coding CLI implement them, and a
technical reviewer check the exact commit. Git carries the work between sessions.
Open the dashboard to see who acts next, why a change came back and which
approvals still count.

**v0.1 preview** · Python 3.11+ · Git 2.28+ · macOS / Linux · standard library

[![Six delivery stages, with synthetic tickets and version history](docs/preview.png)](docs/demo.mp4)

*The [34-second walkthrough](docs/demo.mp4) uses the sample board. No private tasks or messages are included.*

## Try it locally

Run from a checkout of this version. You need Python and Git. The demo uses
temporary repositories, a deterministic worker and a real local test. No model
account, remote repository or package install is required.

```sh
python3 bridge.py demo
```

Open **[127.0.0.1:8765](http://127.0.0.1:8765)**. Select **APP-1** to inspect its
commit, self-test and simulated PM review. **APP-2** is still queued.
Stop with Ctrl+C to remove the temporary workspace.

To try an approval, run `python3 bridge.py demo --reviewer tech`. Select
APP-1, choose **通过** (accept) or **退修** (return), and enter the current
session's terminal token. Accept moves the card to owner confirmation. No merge
is performed. The dashboard currently uses Chinese labels.

For the original read-only sample with two projects, run `python3 server.py`
and open [port 8792](http://127.0.0.1:8792).

## How it works

```mermaid
flowchart LR
    O[Owner] --> A[Architect]
    A --> P[Project manager]
    P -->|Ticket| G[(Private Git mailbox)]
    G --> R[Local runner]
    R --> W[Per-ticket worktree]
    W --> C[Coding CLI]
    C --> T[Commit and test]
    T -->|Versioned receipt| G
    G --> D[Local board]
    D -. Optional receipt .-> G
    T --> M[PM review]
    M -->|Selected tickets| V[Technical review]
    M -->|Routine| H[Owner]
    V --> H
    H --> X[External merge]
    M -->|Rework| R
    V -->|Rework| R
```

- **Use different tools for different jobs.** Keep architecture and review on
  your preferred reasoning model. Use a cost-effective coding CLI for implementation.
  Cloud agents participate through the [Git protocol](docs/protocol.md) or an operator.
- **Resume work across sessions.** A failed branch push leaves the tested SHA
  in the queue. The next tick retries delivery without another generation.
- **Choose where to review.** Lite skips technical review, Balanced adds it for
  milestones, Strict adds it for every ticket. All three retain PM and owner gates.
- **Keep control locally.** The board is read-only by default. Explicitly grant
  one session a PM, technical or owner gate. The tool never merges product branches.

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

## A real workflow, illustrated

We used a private delivery workflow to develop GoalPilot. A cloud PM coordinated
work, a local coding agent implemented tickets, and technical and quality reviewers
checked milestones. The diagram documents that team's policies, including an
earlier approval path. Its examples are synthetic. The public preview implements
a smaller configurable workflow.

[![GoalPilot roles, decision gates and rework paths](docs/goalpilot-flow.svg)](docs/goalpilot-flow.svg)

[Interactive map](goalpilot.html) · [Case study](docs/showcase.zh-CN.md) · [Original sample evaluation](docs/evaluation.md)

## Build with us

Try another CLI, add a translation or share a small reproducible workflow.
See [contributing](CONTRIBUTING.md), [roadmap](docs/roadmap.md) and the
[role prompts](prompts/). Licensed under [Apache-2.0](LICENSE).
