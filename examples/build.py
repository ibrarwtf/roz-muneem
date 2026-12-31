"""Rebuild examples/northwind: a small made-up project, written only through roz commands.

Run from the repo root: python examples/build.py
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from roz.cli import main  # noqa: E402

DEST = HERE / "northwind"


def roz(*args, now=None):
    if now:
        os.environ["ROZ_NOW"] = now
    rc = main(list(args))
    if rc:
        raise SystemExit(f"roz {' '.join(args)} failed ({rc})")


if DEST.exists():
    shutil.rmtree(DEST)
DEST.mkdir(parents=True)
os.chdir(DEST)
roz("init", "--owner", "Sam", "--timezone", "Europe/Berlin")
(DEST / "CLAUDE.md").write_text((DEST / "CLAUDE.md").read_text(encoding="utf-8").replace(
    "# Project\n\nWhat this project is, in a few lines.",
    "# Northwind checkout\n\nSam is a backend engineer on the checkout team at Northwind (a made-up company). "
    "This repo keeps the context of that work.").replace(
    "Where lines come from, for /day-start to read: chat channels, the ticket project, "
    "mail labels, calendar, meeting notes. One per line.",
    "- Slack: #checkout-team, DMs with Priya\n- Jira: project CHK\n- GitHub: northwind/checkout-api pull requests\n"
    "- Calendar: sprint planning (Mondays), demo (Fridays)"), encoding="utf-8")
(DEST / "team" / "team.md").write_text(
    "# Team\n\nCheckout team at Northwind (made-up). [[Priya]] runs product, [[Diego]] leads engineering, "
    "[[Sam]] owns the payment API. Planning on Mondays, demo on Fridays, everything else async in "
    "[[slack-checkout-team]].\n", encoding="utf-8")

for args in [
    ("Priya", "person", "product manager, checkout", ["Priya Shah"]),
    ("Diego", "person", "tech lead, checkout", ["Diego Alvarez"]),
    ("Mei", "person", "SRE on call for payments", []),
    ("northwind", "org", "the company (made-up)", []),
    ("checkout-api", "service", "the payment API behind checkout", ["payments API"]),
    ("staging", "env", "pre-production environment", ["stage"]),
    ("slack-checkout-team", "channel", "Slack channel of the checkout team", ["#checkout-team"]),
    ("slack-priya", "channel", "Slack DM with Priya", []),
    ("slo", "term", "service level objective: the reliability target we promise", ["SLO"]),
    ("2026-12-30-sprint-planning", "meeting", "Sprint planning, 30 Dec", []),
]:
    name, typ, summ, aliases = args
    extra = [a for al in aliases for a in ("--alias", al)]
    roz("name", "add", name, "--type", typ, "--summary", summ, *extra, now="2026-12-29 09:00")
(DEST / "meetings" / "2026-12-30-sprint-planning.md").write_text(
    "---\ntype: meeting\nsummary: Sprint planning, 30 Dec\naliases: []\n---\n\n# Sprint planning, 30 Dec\n\n"
    "Who: [[Priya]], [[Diego]], [[Sam]]. Transcript: sources/transcripts/2026-12-30-sprint-planning.md (not included).\n\n"
    "## Decided\n- 04:10 Retries capped at 3 with jitter ([[Diego]]).\n\n"
    "## To do\n- 12:30 [[Sam]]: retry fix merged by Friday.\n\n## Open\n- 15:05 Who reviews the SLO change?\n\n"
    "## Read of the room\n- [[Priya]] worried about the Friday release; [[Diego]] calm.\n", encoding="utf-8")

day1 = [
    ("09:05", "did · [[checkout-api]] · error rate up after the 18:00 deploy → rolled back · src: INC-17"),
    ("09:30", "said · [[checkout-api]] · [[Mei]] > [[Sam]]: rollback done, errors back to normal · src: [[slack-checkout-team]] 09:30"),
    ("09:40", "todo · [[checkout-api]] · #inc17-postmortem write the INC-17 postmortem on:[[2027-01-04]] · src: INC-17"),
    ("11:15", "fact · [[staging]] · db-version:: 15.3 · src: [[slack-checkout-team]] 11:15"),
    ("16:20", "owe · [[staging]] · #staging-db-access [[Diego]] > [[Sam]]: staging db read access on:[[2027-01-04]] · src: [[slack-checkout-team]] 16:20"),
]
day2 = [
    ("10:00", "did · [[2026-12-30-sprint-planning]] · sprint planning → retry fix and SLO change in this sprint · src: [[2026-12-30-sprint-planning]]"),
    ("10:04", "decided · [[checkout-api]] · retries capped at 3 with jitter; rejected: unlimited retries (storms) · src: [[2026-12-30-sprint-planning]] 04:10"),
    ("10:12", "owe! · [[checkout-api]] · #retry-fix [[Sam]] > [[Priya]]: retry fix merged on:[[2027-01-02]] · src: [[2026-12-30-sprint-planning]] 12:30"),
    ("10:15", "todo · [[slo]] · #slo-reviewer find out who reviews the SLO change · src: [[2026-12-30-sprint-planning]] 15:05"),
    ("14:40", "did · [[checkout-api]] · load test on [[staging]] → p99 410 ms at 2,000 rps · src: notes/load-test.md"),
    ("17:05", "said · [[checkout-api]] · [[Sam]] > [[Priya]]: retry fix in review, load test fine · src: [[slack-priya]] 17:05"),
]
day3 = [
    ("09:50", "said · [[staging]] · [[Diego]] > [[Sam]]: you have read access to the staging db now · src: [[slack-checkout-team]] 09:50"),
    ("09:52", "done · [[staging]] · #staging-db-access · src: [[slack-checkout-team]] 09:50"),
    ("09:55", "fact · [[staging]] · db-version:: 15.4 · src: [[slack-checkout-team]] 09:50"),
    ("12:30", "did! · [[checkout-api]] · retry fix merged and deployed → errors flat for 2 hours · src: PR-482"),
    ("12:31", "done · [[checkout-api]] · #retry-fix · src: PR-482"),
    ("15:00", "fact · [[Priya]] · prefers:: a short written update before the Friday demo · src: [[slack-priya]] 14:58"),
    ("16:08", "said · [[slo]] · [[Diego]] > [[Sam]]: I'll review the SLO change, give me till Tuesday · src: [[slack-checkout-team]] 16:08"),
    ("16:09", "done · [[slo]] · #slo-reviewer → [[Diego]] reviews it · src: [[slack-checkout-team]] 16:08"),
    ("16:10", "owe · [[slo]] · #slo-review [[Diego]] > [[Sam]]: review the SLO change on:[[2027-01-05]] · src: [[slack-checkout-team]] 16:08"),
    ("17:10", "todo! · [[checkout-api]] · #demo-update short written update for [[Priya]] on:[[2027-01-01]] · src: [[slack-priya]] 14:58"),
]
for date, lines in (("2026-12-29", day1), ("2026-12-30", day2), ("2026-12-31", day3)):
    for t, line in lines:
        roz("log", line, now=f"{date} {t}")
roz("log", "did · [[checkout-api]] · load test numbers in notes · src: notes/load-test.md",
    "--detail", "2,000 rps for 10 minutes, ceiling at 2,400 rps", now="2026-12-30 14:45")
(DEST / "notes" / "load-test.md").write_text(
    "# Load test, 30 Dec\n\nk6 against [[staging]], 2,000 rps for 10 minutes: p99 410 ms, 0 errors. "
    "Ceiling at 2,400 rps (db connections).\n", encoding="utf-8")
(DEST / "notes" / ".gitkeep").unlink(missing_ok=True)
(DEST / "things" / ".gitkeep").unlink(missing_ok=True)
roz("sync", now="2026-12-31 17:30")
(DEST / "timeline" / "timeline.md").write_text(
    "# Timeline\n\nA few bullets per day, one line per week. Written at day end from the day files' ! lines.\n\n"
    "- [[2026-12-29]] INC-17: bad deploy rolled back; postmortem owed by [[2027-01-04]].\n"
    "- [[2026-12-30]] Sprint planning: retry fix and SLO change; retries capped at 3.\n"
    "- [[2026-12-31]] Retry fix shipped (PR-482); staging db access granted.\n", encoding="utf-8")
roz("plate", now="2026-12-31 17:30")
roz("check", now="2026-12-31 17:30")
print(f"example rebuilt in {DEST}")
