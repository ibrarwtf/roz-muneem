"""Core model: project, pages (names), day files, lines, open items."""
from __future__ import annotations

import datetime as dt
import difflib
import json
import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo

MARKERS = ("did", "said", "decided", "fact", "owe", "todo", "done")
CORE_TYPES = ("person", "org", "project", "repo", "service", "env", "machine",
              "channel", "doc", "meeting", "term", "topic")
LINE_CAP = 240
SEP = " · "
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")

LINE_RE = re.compile(
    r"^- (?P<time>\d{2}:\d{2}) · (?P<marker>[a-z]+)(?P<flags>[!?]*) · "
    r"(?P<subject>\[\[[^\]]+\]\]) · (?P<text>.*) · src: (?P<src>.+)$")
NAME_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLUG_RE = re.compile(r"#([a-z0-9]+(?:-[a-z0-9]+)*)\b")
ON_RE = re.compile(r"\bon:(\S*)")
ON_OK = re.compile(r"\bon:\[\[(\d{4}-\d{2}-\d{2})\]\]")
PERSON_NAME = re.compile(r"^[A-Z][\w'.-]*( [A-Z][\w'.-]*){0,2}$")
THING_NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MEETING_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(-[a-z0-9]+)*$")
FACT_RE = re.compile(r"^(?P<attr>[a-z][a-z0-9_.-]*):: (?P<value>.+)$")
PAGE_FACT = re.compile(r"^- (?P<attr>[a-z][a-z0-9_.-]*):: (?P<value>.*?) · from \[\[(?P<date>\d{4}-\d{2}-\d{2})\]\] (?P<time>\d{2}:\d{2}) · src: (?P<rest>.*)$")
PARTY = re.compile(r"\[\[(?P<a>[^\]]+)\]\](?: > \[\[(?P<b>[^\]]+)\]\])?: ")

# A light guard, not a scanner: catches the obvious "password: ..." and pasted private keys.
SECRET_RE = re.compile(r"PRIVATE KEY-----|\b(password|passwd|secret|api[_ -]?key|token)\s*[:=]\s*\S+", re.I)


class RozError(Exception):
    """A refusal: the message says what is wrong and how to fix it."""


# ---------- small helpers ----------

def read(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def write(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def front_matter(text: str) -> tuple[dict, str]:
    """Minimal front matter: `key: value` and `key: [a, b]`. Returns (meta, body)."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end < 0:
        return {}, text
    meta = {}
    for raw in text[4:end].splitlines():
        if ":" not in raw:
            continue
        k, v = raw.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k.strip()] = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        else:
            meta[k.strip()] = v
    body = text[end + 4:].lstrip("\n")
    return meta, body


def dump_front_matter(meta: dict) -> str:
    out = ["---"]
    for k, v in meta.items():
        out.append(f"{k}: [{', '.join(v)}]" if isinstance(v, list) else f"{k}: {v}")
    out.append("---")
    return "\n".join(out) + "\n"


def has_secret(text: str) -> bool:
    return bool(SECRET_RE.search(text))


# ---------- lines ----------

@dataclass
class Line:
    raw: str
    date: str = ""            # work day YYYY-MM-DD
    time: str = ""
    marker: str = ""
    flags: str = ""
    subject: str = ""
    text: str = ""
    src: str = ""
    details: list = field(default_factory=list)
    lineno: int = 0
    path: Path | None = None

    @property
    def names(self) -> list[str]:
        return NAME_RE.findall(self.raw)

    @property
    def slug(self) -> str | None:
        m = SLUG_RE.search(self.text)
        return m.group(1) if m else None

    @property
    def on(self) -> str | None:
        m = ON_OK.search(self.text)
        return m.group(1) if m else None

    @property
    def parties(self) -> tuple[str | None, str | None]:
        m = PARTY.search(self.text)
        return (m.group("a"), m.group("b")) if m else (None, None)

    def stamp(self) -> str:
        return f"{self.date} {self.time}"


def parse_line(raw: str) -> Line | None:
    m = LINE_RE.match(raw)
    if not m:
        return None
    return Line(raw=raw, time=m["time"], marker=m["marker"], flags=m["flags"],
                subject=m["subject"][2:-2], text=m["text"], src=m["src"])


def line_shape_errors(ln: Line) -> list[str]:
    """Checks that need no project knowledge."""
    e = []
    if len(ln.raw) > LINE_CAP:
        e.append(f"line is {len(ln.raw)} characters, the cap is {LINE_CAP}: keep one claim, "
                 "move detail to --detail sub-bullets, a ## section or notes/")
    h, mi = int(ln.time[:2]), int(ln.time[3:])
    if h > 23 or mi > 59:
        e.append(f"time {ln.time} is not a clock time")
    if ln.marker not in MARKERS:
        e.append(f"marker '{ln.marker}' is not one of: {', '.join(MARKERS)}")
    if len(set(ln.flags)) != len(ln.flags):
        e.append("flags repeat: use at most one ! and one ?")
    if not ln.src.strip():
        e.append("src is empty: say where this came from (channel and time, file, URL, PR, or me)")
    for tok in ON_RE.findall(ln.text):
        if not re.fullmatch(r"\[\[\d{4}-\d{2}-\d{2}\]\]", tok):
            e.append(f"on:{tok} must be on:[[YYYY-MM-DD]]")
    t = ln.text
    if ln.marker == "said" and not PARTY.match(t):
        e.append("said text starts with [[From]] > [[To]]: or [[From]]:")
    if ln.marker == "owe":
        if not re.match(r"^#[a-z0-9-]+ \[\[[^\]]+\]\] > \[\[[^\]]+\]\]: ", t):
            e.append("owe text is: #slug [[Debtor]] > [[Creditor]]: what on:[[date]]")
    if ln.marker == "todo" and not re.match(r"^#[a-z0-9-]+ \S", t):
        e.append("todo text is: #slug what [on:[[date]]]")
    if ln.marker == "done" and not re.match(r"^#[a-z0-9-]+( dropped: .+| → .+)?$", t):
        e.append("done text is: #slug, #slug dropped: reason, or #slug → outcome")
    if ln.marker == "fact" and not FACT_RE.match(t):
        e.append("fact text is: attr:: value (lowercase attr)")
    if has_secret(ln.raw):
        e.append("looks like a password or key: never write secrets; say where it is kept instead")
    return e


# ---------- project ----------

@dataclass
class Page:
    name: str
    path: Path
    type: str
    summary: str
    aliases: list


class Project:
    def __init__(self, root: Path):
        self.root = root
        cfg_text = read(root / "roz.toml")
        try:
            self.cfg = tomllib.loads(cfg_text)
        except tomllib.TOMLDecodeError as ex:
            raise RozError(f"roz.toml does not parse: {ex}")
        self.owner = self.cfg.get("owner", "")
        self.tz_problem = ""
        try:
            self.tz = ZoneInfo(self.cfg.get("timezone", "UTC"))
        except Exception:  # no time zone data here (Windows without tzdata): use the machine's zone
            self.tz = dt.datetime.now().astimezone().tzinfo
            self.tz_problem = (f"timezone '{self.cfg.get('timezone')}' cannot be loaded here, so roz uses this "
                               "machine's time zone: check the name, or pip install tzdata")
        hh, mm = self.cfg.get("day_starts", "00:00").split(":")
        self.day_starts = dt.timedelta(hours=int(hh), minutes=int(mm))
        self.types = tuple(CORE_TYPES) + tuple(self.cfg.get("types", []))
        self._pages = None

    # --- finding ---
    @staticmethod
    def find(start: Path | None = None) -> "Project":
        p = (start or Path.cwd()).resolve()
        for d in [p, *p.parents]:
            if (d / "roz.toml").exists():
                return Project(d)
        raise RozError("no roz.toml here or above: run roz init in the project folder")

    # --- time ---
    def now(self) -> dt.datetime:
        fixed = os.environ.get("ROZ_NOW")  # for tests and imports
        if fixed:
            return dt.datetime.strptime(fixed, "%Y-%m-%d %H:%M").replace(tzinfo=self.tz)
        return dt.datetime.now(self.tz)

    def work_day(self, moment: dt.datetime) -> dt.date:
        return (moment - self.day_starts).date()

    def today(self) -> dt.date:
        return self.work_day(self.now())

    def day_path(self, day: dt.date) -> Path:
        return self.root / "timeline" / day.strftime("%Y-%m") / f"{day:%Y-%m-%d}-{DAYS[day.weekday()]}.md"

    def day_files(self) -> list[Path]:
        return sorted((self.root / "timeline").glob("????-??/????-??-??-*.md"))

    # --- names ---
    def pages(self) -> dict[str, Page]:
        if self._pages is None:
            pages = {}
            for folder in ("team", "things", "meetings"):
                for p in sorted((self.root / folder).glob("*.md")):
                    if folder == "team" and p.stem == "team":
                        continue
                    meta, body = front_matter(read(p))
                    typ = meta.get("type", "meeting" if folder == "meetings" else "")
                    summ = meta.get("summary", "")
                    if folder == "meetings" and not summ:
                        m = re.search(r"^# (.+)$", body, re.M)
                        summ = m.group(1) if m else ""
                    al = meta.get("aliases", [])
                    pages[p.stem] = Page(p.stem, p, typ, summ, al if isinstance(al, list) else [al])
            self._pages = pages
        return self._pages

    def reset(self):
        self._pages = None

    def alias_map(self) -> dict[str, str]:
        m = {}
        for pg in self.pages().values():
            for a in pg.aliases:
                m[a.lower()] = pg.name
        return m

    def resolve(self, name: str) -> tuple[str | None, str | None]:
        """(canonical, problem). Dates are always fine."""
        if DATE_RE.match(name):
            return name, None
        pages = self.pages()
        if name in pages:
            return name, None
        al = self.alias_map()
        if name.lower() in al:
            return al[name.lower()], None
        lower = {k.lower(): k for k in pages}
        if name.lower() in lower:
            return lower[name.lower()], None
        pool = list(pages) + [a for pg in pages.values() for a in pg.aliases]
        close = difflib.get_close_matches(name, pool, n=1, cutoff=0.75)
        if close:
            target = al.get(close[0].lower(), close[0])
            return None, f"[[{name}]] is unknown; did you mean [[{target}]]?"
        kind = "person" if PERSON_NAME.match(name) else "<type>"
        return None, (f"[[{name}]] is unknown: add it first with "
                      f"roz name add \"{name}\" --type {kind} --summary \"<one line>\"")

    # --- day files ---
    def read_day(self, path: Path) -> tuple[list[str], list[Line], list[str]]:
        """Split a day file into (head lines, log entries, tail lines)."""
        text = read(path)
        rows = text.split("\n")
        head, log, tail = [], [], []
        stage = "head"
        day = path.name[:10]
        for i, r in enumerate(rows, 1):
            if stage == "head":
                if r.startswith("- "):
                    stage = "log"
                else:
                    head.append(r)
                    continue
            if stage == "log":
                if r.startswith("## "):
                    stage = "tail"
                elif r.startswith("- "):
                    ln = parse_line(r) or Line(raw=r)
                    ln.date, ln.lineno, ln.path = day, i, path
                    log.append(ln)
                    continue
                elif r.startswith("  ") and log:
                    log[-1].details.append(r)
                    continue
                elif r.strip() == "":
                    continue
                else:
                    stage = "tail"
            tail.append(r)
        return head, log, tail

    def write_day(self, path: Path, head: list[str], log: list[Line], tail: list[str]) -> None:
        out = list(head)
        while out and out[-1] == "":
            out.pop()
        out.append("")
        for ln in log:
            out.append(ln.raw)
            out.extend(ln.details)
        if tail:
            out.append("")
            out.extend(tail)
        write(path, "\n".join(out).rstrip("\n") + "\n")

    def new_day_head(self, day: dt.date) -> list[str]:
        return ["---", f"aliases: [{day:%Y-%m-%d}]", "---",
                f"# {day:%Y-%m-%d} {DAYS[day.weekday()].capitalize()}", ""]

    def all_lines(self) -> list[Line]:
        out = []
        for p in self.day_files():
            out.extend(self.read_day(p)[1])
        out.sort(key=lambda l: (l.date, l.time))
        return out

    # --- open items ---
    def open_items(self, upto: list[Line] | None = None) -> tuple[dict, dict]:
        """Replay owe/todo/done. Returns (open: slug -> Line, closed: slug -> Line)."""
        opened, closed = {}, {}
        for ln in (upto if upto is not None else self.all_lines()):
            self.open_items_step(ln, opened, closed)
        return opened, closed

    @staticmethod
    def open_items_step(ln: "Line", opened: dict, closed: dict) -> None:
        s = ln.slug
        if not s or not ln.marker:
            return
        if ln.marker in ("owe", "todo") and s not in closed:
            opened[s] = ln
        elif ln.marker == "done" and s in opened:
            closed[s] = opened.pop(s)

    def holder(self, ln: Line) -> str:
        """'ours', 'waiting' or 'others'."""
        if ln.marker == "todo":
            return "ours"
        a, b = ln.parties
        if a == self.owner:
            return "ours"
        if b == self.owner:
            return "waiting"
        return "others"

    # --- validation with project knowledge ---
    def check_line(self, ln: Line, opened: dict, closed: dict) -> list[str]:
        if not ln.marker:
            return ["not a roz line: - HH:MM · marker · [[subject]] · text · src: source"]
        errs = line_shape_errors(ln)
        for n in ln.names:
            canon, prob = self.resolve(n)
            if prob:
                errs.append(prob)
            elif canon != n and not DATE_RE.match(n):
                errs.append(f"[[{n}]] is another spelling of [[{canon}]]: write [[{canon}]]")
        s = ln.slug
        if ln.marker == "done" and s and s not in opened:
            errs.append(f"#{s} is not open" + (" (already closed)" if s in closed else "")
                        + ": done closes an open owe or todo")
        if ln.marker in ("owe", "todo") and s and s in closed:
            errs.append(f"#{s} was closed already: use a new slug")
        return errs

    # --- state ---
    def state(self) -> dict:
        try:
            return json.loads(read(self.root / ".roz" / "state.json") or "{}")
        except json.JSONDecodeError:
            return {}

    def save_state(self, st: dict) -> None:
        write(self.root / ".roz" / "state.json", json.dumps(st, indent=2))


def canonicalize(text: str, project: Project) -> str:
    """Rewrite alias spellings inside [[...]] to canonical names."""
    def sub(m):
        inner = m.group(1)
        canon, prob = project.resolve(inner)
        return f"[[{canon}]]" if canon and not prob else m.group(0)
    return NAME_RE.sub(lambda m: sub(m) if "|" not in m.group(0) else m.group(0), text)
