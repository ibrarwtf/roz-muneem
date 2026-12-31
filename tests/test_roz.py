import io
import json
import os
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from roz.cli import main


def run(*args, now=None, stdin=None):
    if now:
        os.environ["ROZ_NOW"] = now
    out, err = io.StringIO(), io.StringIO()
    old_stdin = None
    if stdin is not None:
        import sys
        old_stdin, sys.stdin = sys.stdin, io.StringIO(stdin)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            rc = main(list(args))
    finally:
        if old_stdin is not None:
            import sys
            sys.stdin = old_stdin
    return rc, out.getvalue() + err.getvalue()


class RozTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.tmp.name)
        self.root = Path(self.tmp.name)
        rc, _ = run("init", "--owner", "Sam", "--timezone", "Europe/Berlin", "--day-starts", "05:00")
        self.assertEqual(rc, 0)
        os.environ["ROZ_NOW"] = "2026-12-31 10:00"
        for args in (("Priya", "--type", "person", "--summary", "PM", "--alias", "Priya Shah"),
                     ("Diego", "--type", "person", "--summary", "tech lead"),
                     ("checkout-api", "--type", "service", "--summary", "payment API"),
                     ("staging", "--type", "env", "--summary", "staging environment"),
                     ("slack-checkout", "--type", "channel", "--summary", "team channel")):
            rc, o = run("name", "add", *args)
            self.assertEqual(rc, 0, o)

    def tearDown(self):
        os.chdir(self.cwd)
        os.environ.pop("ROZ_NOW", None)
        self.tmp.cleanup()

    def day(self, name):
        return (self.root / "timeline" / name[:7] / name).read_text(encoding="utf-8")

    def test_refusals(self):
        bad = [
            "note · [[checkout-api]] · x · src: me",
            "did · [[checkout-api]] · x · src: ",
            "did · [[chekout-api]] · x · src: me",
            "did · [[checkout-api]] · token = abc123 · src: me",
            "owe · [[checkout-api]] · #a fix it · src: me",
            "fact · [[checkout-api]] · p99 is 400 · src: me",
            "done · [[checkout-api]] · #never-opened · src: me",
            "todo · [[checkout-api]] · #x thing on:2027-01-01 · src: me",
            "did · [[checkout-api]] · " + "x" * 260 + " · src: me",
        ]
        for line in bad:
            rc, o = run("log", line)
            self.assertEqual(rc, 2, line)
        rc, o = run("log", "did · [[chekout-api]] · x · src: me")
        self.assertIn("did you mean [[checkout-api]]", o)

    def test_alias_rewritten_and_work_day(self):
        rc, o = run("log", "said · [[checkout-api]] · [[Priya Shah]] > [[Sam]]: ship it? · src: [[slack-checkout]] 03:10",
                    "--at", "03:10")
        self.assertEqual(rc, 0, o)
        # 03:10 on the 31st is before day_starts 05:00 -> work day 2026-12-30
        self.assertIn("[[Priya]] > [[Sam]]", self.day("2026-12-30-wed.md"))

    def test_open_items_plate_and_done(self):
        run("log", "owe! · [[checkout-api]] · #retry-fix [[Sam]] > [[Priya]]: merge retry fix on:[[2027-01-02]] · src: me")
        run("log", "owe · [[staging]] · #db-access [[Diego]] > [[Sam]]: staging db access on:[[2027-01-05]] · src: me")
        run("log", "todo · [[checkout-api]] · #flaky-test look at the flaky test · src: me")
        plate = (self.root / "plate.md").read_text(encoding="utf-8")
        now, waiting, later = plate.split("## Waiting")[0], plate.split("## Waiting")[1].split("## Later")[0], plate.split("## Later")[1]
        self.assertIn("#retry-fix", now)
        self.assertIn("#db-access", waiting)
        self.assertIn("#flaky-test", later)
        rc, o = run("log", "done · [[checkout-api]] · #retry-fix · src: PR-482", now="2026-12-31 11:00")
        self.assertEqual(rc, 0, o)
        self.assertNotIn("#retry-fix", (self.root / "plate.md").read_text(encoding="utf-8"))
        rc, o = run("log", "todo · [[checkout-api]] · #retry-fix again · src: me")
        self.assertEqual(rc, 2)
        rc, o = run("check")
        self.assertEqual(rc, 0, o)

    def test_hand_edited_plate_is_caught(self):
        (self.root / "plate.md").write_text("# Plate\n- my own item\n", encoding="utf-8")
        rc, o = run("check")
        self.assertEqual(rc, 1)
        self.assertIn("plate.md is stale or was edited by hand", o)

    def test_sync(self):
        run("log", "fact · [[staging]] · db-version:: 15.3 · src: me", now="2026-12-31 09:00")
        run("log", "fact · [[staging]] · db-version:: 15.4 · src: me", now="2026-12-31 10:00")
        rc, o = run("sync")
        self.assertEqual(rc, 0, o)
        page = (self.root / "things" / "staging.md").read_text(encoding="utf-8")
        self.assertIn("db-version:: 15.4 · from [[2026-12-31]] 10:00", page)
        self.assertEqual(page.count("db-version::"), 1)
        rc, o = run("sync")
        self.assertIn("up to date", o)

    def test_rename(self):
        run("log", "did · [[staging]] · deployed v2 · src: me")
        rc, o = run("name", "rename", "staging", "stage-eu")
        self.assertEqual(rc, 0, o)
        self.assertIn("[[stage-eu]]", self.day("2026-12-31-thu.md"))
        rc, o = run("log", "did · [[staging]] · old name still resolves · src: me")
        self.assertEqual(rc, 0, o)
        self.assertIn("[[stage-eu]] · old name", self.day("2026-12-31-thu.md"))
        rc, o = run("check")
        self.assertEqual(rc, 0, o)

    def test_views(self):
        run("log", "said · [[checkout-api]] · [[Sam]] > [[Priya]]: fix is in review · src: [[slack-checkout]] 09:00", "--at", "09:00")
        run("log", "did · [[checkout-api]] · merged PR-482 → deployed to [[staging]] · src: PR-482")
        run("log", "decided · [[checkout-api]] · cap retries at 3; rejected: unlimited · src: me")
        _, o = run("view", "about", "checkout-api")
        self.assertIn("cap retries", o)
        _, o = run("view", "about", "staging")
        self.assertIn("deployed to", o)
        _, o = run("view", "decisions")
        self.assertIn("cap retries", o)
        _, o = run("view", "day")
        self.assertIn("fix is in review", o)

    def test_commits_touch_only_context(self):
        g = lambda *a: subprocess.run(["git", *a], cwd=self.root, capture_output=True, text=True).stdout
        g("init", "-q")
        g("config", "user.email", "roz-test@users.noreply.github.com")
        g("config", "user.name", "t")
        (self.root / "report.md").write_text("half-done deliverable\n", encoding="utf-8")
        run("log", "did · [[checkout-api]] · started · src: me")
        rc, o = run("commit")
        self.assertEqual(rc, 0, o)
        run("log", "did · [[checkout-api]] · shipped · src: me", now="2026-12-31 11:00")
        rc, o = run("day", "end")
        self.assertEqual(rc, 0, o)
        self.assertIn("day 2026-12-31", g("log", "--oneline"))
        self.assertIn("log 2026-12-31 10:00", g("log", "--oneline"))
        self.assertIn("?? report.md", g("status", "--short"))  # never swept into a context commit
        rc, o = run("commit")
        self.assertIn("nothing new", o)

    def test_hooks_silent_outside_projects(self):
        with tempfile.TemporaryDirectory() as other:
            os.chdir(other)
            for event in ("session-start", "pre-compact", "stop"):
                rc, o = run("hook", event, stdin="{}")
                self.assertEqual((rc, o), (0, ""))
            os.chdir(self.root)

    def test_hooks(self):
        run("log", "did · [[checkout-api]] · shipped · src: me")
        rc, o = run("hook", "session-start")
        self.assertIn("work day 2026-12-31", o)
        self.assertIn("shipped", o)
        rc, o = run("hook", "stop", stdin=json.dumps({"session_id": "s1"}), now="2026-12-31 10:00")
        self.assertEqual(o.strip(), "")  # just logged: no nudge
        rc, o = run("hook", "stop", stdin=json.dumps({"session_id": "s1"}), now="2026-12-31 11:00")
        self.assertIn('"block"', o)  # quiet for 45+ minutes: one nudge
        rc, o = run("hook", "stop", stdin=json.dumps({"session_id": "s1"}), now="2026-12-31 11:10")
        self.assertEqual(o.strip(), "")  # not again within 45 minutes
        rc, o = run("hook", "stop", stdin=json.dumps({"session_id": "s1", "stop_hook_active": True}),
                    now="2026-12-31 12:00")
        self.assertEqual(o.strip(), "")


if __name__ == "__main__":
    unittest.main()
