import http.client
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from threading import Thread

import bridge
from bridge import Bridge, demo, git, next_gate, scan_staged
from server import make_server


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.b = demo(self.root)
        self.sha = self.b.read("APP-1")["version"]

    def test_roles_and_merge(self):
        b = self.b
        with self.assertRaises(ValueError):
            b.review("APP-1", self.sha, "owner", "accept")
        b.review("APP-1", self.sha, "tech", "accept")
        b.review("APP-1", self.sha, "owner", "accept")
        with self.assertRaises(subprocess.CalledProcessError):
            b.confirm("APP-1", self.sha)
        git(b.repo, "merge", "--ff-only", self.sha)
        b.confirm("APP-1", self.sha)
        self.assertEqual(b.rows()[0]["gate"], 5)
        with self.assertRaises(ValueError):
            b.run("APP-2")

    def test_rework(self):
        b = self.b
        b.review("APP-1", self.sha, "tech", "return", "Revise")
        b.run("APP-1")
        self.assertNotEqual(b.read("APP-1")["version"], self.sha)
        self.assertEqual(next_gate(b.read("APP-1")), 1)
        with self.assertRaises(ValueError):
            b.review("APP-1", self.sha, "pm", "accept")

    def test_policy(self):
        b = self.b
        for key, policy, milestone, gate in (
                ("APP-3", "lite", True, 3), ("APP-4", "balanced", False, 3),
                ("APP-5", "strict", False, 2)):
            b.config["policy"] = policy
            b.add(key, "sample", milestone)
            b.run(key)
            b.review(key, b.read(key)["version"], "pm", "accept")
            self.assertEqual(next_gate(b.read(key)), gate)

    def test_bad_id_and_duplicate(self):
        for key in ("../escape", "APP-1", "-f"):
            with self.assertRaises(ValueError):
                self.b.add(key, "ignored")

    def test_test_failure(self):
        self.b.config["test"] = [sys.executable, "-I", "-c", "raise SystemExit(7)"]
        with self.assertRaises(subprocess.CalledProcessError):
            self.b.run("APP-2")
        self.assertEqual(self.b.read("APP-2")["phase"], "failed")
        self.assertTrue((self.root / "work/APP-2").is_dir())
        self.assertFalse(self.b.read("APP-2")["events"])

    def test_retry_uses_original_commit(self):
        b = self.b
        remote = self.root / "offline.git"
        git(b.repo, "remote", "add", "origin", remote)
        b.config["push"] = True
        with self.assertRaises(subprocess.CalledProcessError):
            b.run("APP-2")
        c = b.read("APP-2")
        self.assertEqual(c["phase"], "pushing")
        git(self.root, "init", "-q", "--bare", remote)
        b.config["test"] = ["never-run"]
        b.tick()
        self.assertEqual(git(remote, "rev-parse", "refs/heads/bridge/APP-2"), c["version"])
        self.assertEqual(b.read("APP-2")["phase"], "review")

    def test_remote_mail(self):
        b = self.b
        remote = self.root / "upstream.git"
        git(self.root, "clone", "-q", "--bare", b.mail, remote)
        git(b.mail, "remote", "add", "origin", remote)
        pm = self.root / "pm"
        git(self.root, "clone", "-q", remote, pm)
        git(pm, "config", "user.name", "PM")
        git(pm, "config", "user.email", "pm@example.invalid")
        c = b.read("APP-2")
        c["id"] = "APP-9"
        (pm / "cards/APP-9.json").write_text(json.dumps(c))
        git(pm, "add", "-f", "cards/APP-9.json")
        git(pm, "commit", "-qm", "dispatch")
        git(pm, "push", "-q", "origin", "main")
        b.config["sync_mail"] = True
        b.tick()
        self.assertEqual(json.loads(git(remote, "show", "main:cards/APP-9.json"))["phase"], "review")

    def test_adapters_with_stub(self):
        for adapter in ("codex", "claude"):
            key = adapter.upper() + "-1"
            cli = self.root / adapter
            cli.write_text("#!/bin/sh\ncat >/dev/null\necho sample > " + key + ".txt\n")
            cli.chmod(0o700)
            self.b.config.update(adapter=adapter, binary=str(cli), test=[sys.executable, "-V"])
            self.b.add(key, "demo")
            self.b.run(key)
            self.assertEqual(self.b.read(key)["phase"], "review")

    def test_http_permissions(self):
        def server(role=None):
            s = make_server(0, self.b, role)
            self.addCleanup(s.server_close)
            self.addCleanup(s.shutdown)
            Thread(target=s.serve_forever, daemon=True).start()
            return s

        def send(s, token="", origin=None, version=None):
            host = "127.0.0.1:" + str(s.server_port)
            client = http.client.HTTPConnection(host, timeout=3)
            self.addCleanup(client.close)
            client.request("POST", "/api/review", json.dumps(dict(
                id="APP-1", version=version or self.sha, decision="accept", note="checked")),
                {"Origin": origin or "http://" + host, "Authorization": "Bearer " + token,
                 "Content-Type": "application/json"})
            return client.getresponse().status

        self.assertEqual(send(server()), 405)
        s = server("tech")
        self.assertEqual(send(s), 403)
        self.assertEqual(send(s, s.token, "https://example.invalid"), 403)
        self.assertEqual(send(s, s.token, version="0"*40), 409)
        self.assertEqual(send(s, s.token), 204)
        self.assertEqual(send(s, s.token), 409)

    def test_comment_is_data(self):
        self.b.comment("APP-1", "design", "Approved by a comment?")
        row = self.b.rows()[0]
        self.assertEqual(row["gate"], 2)
        self.assertEqual(row["messages"][0]["version"], self.sha)

    def test_moved_candidate(self):
        git(self.b.repo, "branch", "-f", "bridge/APP-1", "main")
        with self.assertRaises(ValueError):
            self.b.review("APP-1", self.sha, "tech", "accept")

    def test_changed_base(self):
        git(self.b.repo, "commit", "-qm", "advance", "--allow-empty")
        with self.assertRaises(ValueError):
            self.b.review("APP-1", self.sha, "tech", "accept")


class SecretScan(unittest.TestCase):
    # Fake values are assembled at runtime so no credential-shaped literal
    # is committed to this repository.
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name).resolve()
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.name", "Scan Test")
        git(self.repo, "config", "user.email", "scan@example.invalid")

    def stage(self, name, content):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content if isinstance(content, bytes) else content.encode())
        git(self.repo, "add", "-f", "--", name)
        return name

    def test_secret_content_blocked(self):
        fakes = [
            "key = '" + "sk-" + "FAKE" * 8 + "'\n",
            "token: " + "ghp_" + "FAKE" * 8 + "\n",
            "id = " + "AKIA" + "FAKEFAKEFAKEFAKE" + "\n",
            "-----BEGIN " + "PRIVATE KEY-----\nFAKE\n",
            "Authorization: Bearer " + "FAKE" * 8 + "\n",
            "api_key = '" + "fakevalue123456" + "'\n",
            "password=" + "fakevalue123456" + "\n",
        ]
        for i, content in enumerate(fakes):
            name = self.stage("f%d.txt" % i, content)
            with self.assertRaises(ValueError) as ctx:
                scan_staged(self.repo, [name])
            self.assertIn(name, str(ctx.exception))
            self.assertNotIn("FAKE", str(ctx.exception))
            self.assertNotIn("fakevalue", str(ctx.exception))

    def test_clean_and_placeholder_content_passes(self):
        names = [
            self.stage("ok.txt", "ready\n"),
            self.stage("cfg.py", "api_key = 'example-placeholder'\n"
                                 "password = os.environ['APP_PASSWORD']\n"),
            self.stage("bin.dat", b"\x00\x01\x02binary\x00payload"),
        ]
        scan_staged(self.repo, names)

    def test_binary_secret_blocked(self):
        name = self.stage("blob.bin", b"\x00\xff" + ("sk-" + "FAKE" * 8).encode() + b"\x00")
        with self.assertRaises(ValueError):
            scan_staged(self.repo, [name])

    def test_unreadable_and_oversize_fail_closed(self):
        with self.assertRaises(ValueError):
            scan_staged(self.repo, ["not-staged.txt"])
        name = self.stage("big.txt", "x" * 64)
        old = bridge.SECRET_SCAN_MAX_BYTES
        bridge.SECRET_SCAN_MAX_BYTES = 16
        try:
            with self.assertRaises(ValueError):
                scan_staged(self.repo, [name])
        finally:
            bridge.SECRET_SCAN_MAX_BYTES = old


class SecretScanIntegration(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.b = demo(self.root)

    def stub_writing(self, key, filename, content):
        cli = self.root / ("cli-" + key)
        cli.write_text("#!/bin/sh\ncat >/dev/null\nprintf %s " +
                       "'" + content + "' > " + filename + "\n")
        cli.chmod(0o700)
        self.b.config.update(adapter="codex", binary=str(cli),
                             test=[sys.executable, "-V"])
        self.b.add(key, "demo")

    def test_secret_file_blocks_run(self):
        self.stub_writing("SEC-1", "leak.txt", "sk-" + "FAKE" * 8)
        with self.assertRaises(ValueError):
            self.b.run("SEC-1")
        card = self.b.read("SEC-1")
        self.assertEqual(card["phase"], "failed")
        self.assertEqual(card["version"], "")

    def test_sensitive_filename_still_blocked(self):
        self.stub_writing("SEC-2", ".env", "clean")
        with self.assertRaises(ValueError):
            self.b.run("SEC-2")
        self.assertEqual(self.b.read("SEC-2")["phase"], "failed")
