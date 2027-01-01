# Help build Agent Bridge

Start with a small change. Try the demo and describe a concrete handoff you
would improve. Good starting points include a provider adapter with a fake
executable, localized UI labels and OS compatibility tests.

Use Python 3.11+ on macOS or Linux. Run `python3 -B -m unittest discover -v`
and `git diff --check`. For a UI change, check a phone and a desktop with
synthetic cards. Include a failure case. Do not require accounts, secrets or
provider calls in tests. Discuss new permissions or protocol changes in an
issue before implementation. Contributions are under Apache-2.0.
