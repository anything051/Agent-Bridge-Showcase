# Trust boundaries

Use a dedicated unprivileged OS account or disposable VM, a clean clone
of a trusted project, and a separate private mailbox. Never point the worker at
public submissions. Anyone who can write to the mailbox is trusted as an operator.
Git role labels are workflow metadata, not authentication or signed attestations.
Keep protected branch reviews and merge controls on the Git host.

A worktree isolates edits, not processes, files, credentials or network.
A coding CLI may transmit source and instructions to its provider.
Project hooks, configuration, extensions and tests can execute code with the worker's
permissions. Review those before running. Use a minimal environment, scoped
credentials, provider budgets and external network controls. The runner stages
all non-ignored edits, then applies filename checks plus a fail-closed content
pattern scan before committing: staged blobs matching known secret shapes
(private-key headers, common API-token formats, bearer tokens, credential
assignments) block the run, as do blobs the scanner cannot read or that exceed
its size limit; binary blobs are scanned as bytes. Only the file name and
pattern category are reported, never the matched value. This is a pattern
scan, not a guarantee: encoded, split or novel-format secrets can still pass,
and it only covers files the runner stages, not history or the mailbox. Keep
credentials out of the worktree entirely, and keep push and automatic polling
off until you have reviewed your setup.

The dashboard binds to loopback. Local users can read cards and comments.
Do not expose it through forwarding, a tunnel or reverse proxy.
An optional per-process bearer token authorizes one role on that workstation.
Keep the terminal private. Stop the process to revoke access.

Report security issues privately via GitHub private vulnerability reporting
if available, otherwise contact the maintainer privately before disclosure.
Do not post working credentials or private data.
