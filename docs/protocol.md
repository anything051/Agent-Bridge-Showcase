# Operator guide · 通信与操作指南

## Workspace

Run commands from this checkout. Pass `--home /path/to/workspace` **before**
the subcommand to replace the default `.bridge`. Use a path outside both
the product repository and mailbox. Configure your Git name and email first.

```sh
python3 bridge.py init
# Edit .bridge/bridge.toml
python3 bridge.py doctor
```

The trusted [TOML](../bridge.example.toml) specifies a clean product clone
checked out on the target, a separate mailbox, policy, executable and test argv.
Use an absolute path to an authorized, configured CLI. For Claude Code set
`adapter = "claude"` and change `binary` too. Codex uses workspace-write.
Claude Code requests acceptEdits and excludes Bash. Neither setting isolates
the host. The subprocess inherits the local environment. See [security](../SECURITY.md).
Doctor checks local paths, Git state and binary availability, not account access,
model compatibility or whether your test actually discovers tests.

## One ticket

```sh
python3 bridge.py add APP-10 "Add a short CLI example to the guide" --milestone
python3 bridge.py comment APP-10 pm "Limit the change to documentation"
python3 bridge.py run APP-10
python3 bridge.py list
```

The title is the task brief. Include the scope and acceptance criteria there.
Comments are for human or agent readers and never become automatic instructions.
The worker receives the brief and the most recent gate event. It creates a
`bridge/APP-10` branch in a separate worktree, commits edits, runs the locally
configured test once and checks that HEAD and tracked work remain clean.
The self-test receipt records the adapter and successful exit. Review actual
coverage separately. No raw model output or test logs are copied into the card.

Inspect the diff in the product clone. Copy the full 40-character candidate from
`list` into SHA. Assign each command to the appropriate trusted operator.

```sh
python3 bridge.py review APP-10 "$SHA" pm accept --note "Scope and evidence checked"
python3 bridge.py review APP-10 "$SHA" tech accept --note "Contract checked"
python3 bridge.py review APP-10 "$SHA" owner accept
# After an authorized external merge, update the product clone's target branch.
python3 bridge.py confirm APP-10 "$SHA"
```

Skip the tech command for lite or a non-milestone balanced ticket. To return
instead of accepting, use `return --note "reason"` at the active gate. Run the
returned ticket explicitly. Previous events remain attached to the old SHA.
A moved base requires a new ticket and fresh review. Confirmation checks local
target ancestry, not remote deployment. Squash and rebase merges change identity
and cannot be confirmed this way.

## Private Git mailbox

Initialize **once**. From the first workstation, set a private empty remote and
publish the initial mailbox. Never use the public source repository as a live queue.

```sh
git -C .bridge/mail remote add origin "$PRIVATE_MAIL_URL"
git -C .bridge/mail push -u origin main
python3 bridge.py sync
```

Other operators clone that mailbox's main branch into their own workspace,
copy the example TOML and point it at their separate product clone. Do not
initialize unrelated mailbox histories. Use the same policy. Sync before and
after each handoff. Fetch the candidate into the matching local branch for review
in a separate clone, for example from the product repository directory

```sh
git fetch origin refs/heads/bridge/APP-10:refs/heads/bridge/APP-10
```

`push = true` publishes tested product branches to the product origin.
`sync_mail = true` synchronizes the private mailbox on ticks and publishes a
claim before starting a worker. Git sync only fast-forwards. Use one worker
host, serialize writers, do not edit running cards, and manually reconcile
divergence. Stop the worker before changing configuration.

Each `cards/APP-10.json` is one UTF-8 object. Use the CLI to generate an example.
The fields are id, project (ID prefix), title, base, version, phase, policy,
milestone, technical, events and optional messages and adapter. Each event holds
kind, status, candidate_sha, timestamp and note. Messages have author, version,
timestamp and note. Roles are labels inside a trusted group. Any mailbox writer
can change the files, so use Git host protections for independent authorization.

## Board and worker

- `start` serves a local read-only board. `--port 8765` sets the port.
- `start --reviewer pm` allows just the PM gate for this process. Other choices
  are tech and owner. Supply the terminal token at each write. Stop to revoke.
  The board writes a local receipt. Run sync to share it.
- `tick` processes queued tickets and pending pushes once. `start --worker`
  repeats 60 seconds after each pass. Stop with Ctrl+C between runs.
  A queued ticket can trigger a charge. Use trusted inputs only.
- `pushing` retains the tested commit. Check remote permissions and branch
  conflicts. The next tick retries the same ref without force or regeneration.
- `failed` retains any worktree for inspection. An interruption may leave
  `running`. Verify no worker is active, preserve the diff and local branch,
  then use a fresh ID for recovery. A failed claim sync may require resolving
  mailbox divergence first. There is no automatic replay of interrupted jobs.
- Do not reuse an existing ticket branch or force push to resolve conflicts.
