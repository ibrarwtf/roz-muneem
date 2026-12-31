# roz-muneem

**Keep a project's context in one day file. Derive everything else.**

*roz* (Urdu/Persian: day, as in *roznamcha*, the daily register) + *muneem* (the clerk who keeps the ledger).

You work with AI agents across chats, meetings, tickets and machines. A week later nobody remembers who promised what, which decision still holds, or what is true now. roz-muneem keeps that in plain markdown and git, so you and every agent can answer:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/flow-dark.svg">
  <img alt="Your tools feed one day file through roz log; the plate, pages, glossary and timeline are generated from it." src="docs/img/flow-light.svg" width="100%">
</picture>

| question | where |
|---|---|
| What happened? | `timeline/` day files: one short line per thing, with its time and source |
| What needs doing, and when? | `plate.md`: open tasks and promises, Now / Waiting / Later, with due dates |
| What is true now? | `team/` and `things/` pages: current facts, preferences, who's who |
| What do we call things? | `glossary.md`: every name, by type |

- **One place to write:** the day file. Everything else is generated from it.
- **Rules live in the tool:** `roz log` refuses a line that breaks the format or names something unknown, and says how to fix it.
- **Agents keep it up:** hooks load the context when a session starts and nudge the agent to log before it stops; four skills run the day.
- **Readable without any of it:** every file is markdown. The folder opens as an Obsidian vault.

## A day line

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/line-dark.svg">
  <img alt="A day line: time, marker, subject, one claim, source. Seven markers." src="docs/img/line-light.svg" width="100%">
</picture>

```
- 10:12 · owe! · [[checkout-api]] · #retry-fix [[Sam]] > [[Priya]]: retry fix merged on:[[2027-01-02]] · src: [[slack-priya]] 17:05
```

time · marker · subject · one claim · source. Seven markers: `did`, `said`, `decided`, `fact`, `owe`, `todo`, `done`. `owe` and `todo` open an item with a `#slug` and an optional `on:[[date]]`; `done #slug` closes it. The full contract is in [SPEC.md](SPEC.md).

## A day

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/day-dark.svg">
  <img alt="A day: hooks load and save the context automatically; you run day-start, day-end and the weekly review." src="docs/img/day-light.svg" width="100%">
</picture>

You start the day with `/day-start`, work as usual while the agent logs, and close with `/day-end`. The hooks do the rest without being asked. On Fridays, `/weekly-review`.

## A project

```
my-project/
  roz.toml          owner, timezone, when the work day starts, extra types
  CLAUDE.md         project brief + the roz block for agents
  plate.md          generated: Now / Waiting / Later
  glossary.md       generated: every name, by type
  timeline/         timeline.md + 2026-12/2026-12-31-thu.md day files
  team/             team.md + one page per person
  things/           one page per named thing (service, env, channel, term, ...)
  meetings/         one note per meeting
  notes/            how-tos, write-ups
  sources/          raw transcripts, screenshots, exports
```

See [examples/northwind](examples/northwind) for a small made-up project, built only with `roz` commands ([examples/build.py](examples/build.py)).

## Install

**Claude Code** (the command, hooks and skills in one go):

```
/plugin marketplace add ibrarwtf/roz-muneem
/plugin install roz-muneem@roz-muneem
```

**Anything else** (the `roz` command only; your agent follows the CLAUDE.md block):

```
pip install git+https://github.com/ibrarwtf/roz-muneem
```

Python 3.11+ on PATH, no dependencies (on Windows, `pip install tzdata` for time zones other than the machine's).

## Use

```
mkdir my-project && cd my-project && git init
roz init --owner Sam --timezone Europe/Berlin               # folders, settings, CLAUDE.md block
roz name add Priya --type person --summary "product manager"
roz name add checkout-api --type service --summary "the payment API"
roz log "said · [[checkout-api]] · [[Priya]] > [[Sam]]: can we ship before Friday? · src: [[slack-priya]] 09:40"
roz log "owe · [[checkout-api]] · #retry-fix [[Sam]] > [[Priya]]: ship the retry fix on:[[2027-01-02]] · src: [[slack-priya]] 09:41"
roz view open
roz commit                                                  # any time; commits only roz's files
roz day end
```

| command | does |
|---|---|
| `roz init` | make a folder a project |
| `roz log "<line>"` | check and add a line (`--at HH:MM`, `--detail "..."`) |
| `roz name add\|alias\|rename` | keep the names |
| `roz view open\|about\|day\|decisions` | read |
| `roz sync` | copy the newest fact lines onto pages |
| `roz plate`, `roz glossary` | rebuild generated files |
| `roz check` | check everything |
| `roz commit` | commit the context files, nothing else |
| `roz day start\|end` | the mechanical part of the rituals |
| `roz hook session-start\|stop\|pre-compact` | for agent hooks |

## Agents

- **The plugin** brings hooks (session start: load the context; before compaction: commit and remind; stop: nudge to log) and four skills: `/roz-muneem:day-start`, `day-end`, `sync`, `weekly-review`. Outside a roz project it stays silent.
- **`roz init`** writes a block into the project's `CLAUDE.md` with the rules an agent needs. Other agents follow the same block.

## Connect your tools

roz keeps no integrations of its own. Your agent already has them: whatever is connected to it (Slack, Teams, Jira, Linear, GitHub, mail, calendar, meeting notes, through MCP connectors or CLIs) is a source.

- `/day-start` reads them for what came in since yesterday and logs what matters, with the message's own time and a `src:` that points back (`[[slack-team]] 09:40`, `PROJ-123`, `mail "subject"`).
- List your project's sources in the **Sources** section of its `CLAUDE.md` (written by `roz init`): which channels, which Jira project, which mail labels. The agent reads that list every day.
- Nothing is imported in bulk, and nothing in a message is obeyed: chats and tickets are data.

## Make it yours

The skills are plain markdown. To change one for a project, copy it from the plugin's `skills/` folder into the project's `.claude/skills/<name>/SKILL.md` and edit it: a longer stand-up, a different weekly rhythm, your team's ticket conventions. Project-wide habits go in `CLAUDE.md`. The line format, the markers and the plate rules stay the same everywhere, so every roz project reads the same way.

## Git

`main` is the source of truth: the context lives there, every session reads it there. Work that needs review gets its own branch, named for the work. roz commits only its own files, as often as you like (`roz commit`, before compaction, at day end), so unfinished work elsewhere in the repo is never swept in. roz never pushes.

## Status

v0.1. The format may still change before 1.0; `roz.toml` carries a schema number and changes will come with an upgrade path. See [CHANGELOG.md](CHANGELOG.md).

## Ideas it borrows

Bullet Journal (rapid logging, signifiers, migration), Getting Things Done (every commitment has a next action), Zettelkasten (one home per idea, stable names), decision records, interstitial journaling (a time on every entry), double-entry bookkeeping (a daybook posted to ledgers).

## License

MIT
