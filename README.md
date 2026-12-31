# roz-muneem

**Now that agents can build anything, knowing what to build is the job.**

roz-muneem is the clerk's daybook for you and your agents: what happened, what's owed, what's next.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/flow-dark.svg">
  <img alt="Your tools feed one day file through roz log; the plate, pages, glossary and timeline are generated from it." src="docs/img/flow-light.svg" width="100%">
</picture>

## Install

In Claude Code (the `roz` command, hooks and skills):

```
/plugin marketplace add ibrarwtf/roz-muneem
/plugin install roz-muneem@roz-muneem
```

Other agents: `pip install git+https://github.com/ibrarwtf/roz-muneem`. Needs Python 3.11+.

## Start

In a project folder, ask your agent to set up roz-muneem. It runs:

```
roz init --owner Sam --timezone Europe/Berlin
roz name add Priya --type person --summary "product manager"
```

Then tell your agent what happened, or run `/roz-muneem:day-start`. See [examples/northwind](examples/northwind) for a project after three days.

## A day line

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/line-dark.svg">
  <img alt="A day line: time, marker, subject, one claim, source. Seven markers." src="docs/img/line-light.svg" width="100%">
</picture>

`roz log` refuses a line with an unknown name, no source or a wrong marker, and says how to fix it. The full rules are in [SPEC.md](SPEC.md).

## A day

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/day-dark.svg">
  <img alt="A day: hooks load and save the context automatically; you run day-start, day-end and the weekly review." src="docs/img/day-light.svg" width="100%">
</picture>

## Good to know

- **Your tools are the sources.** Whatever your agent has connected (Slack, Jira, GitHub, mail, calendar, meeting notes) feeds the day. List yours under *Sources* in the project's `CLAUDE.md`.
- **Make it yours.** Skills are plain markdown: copy one into your project's `.claude/skills/` and edit it.
- **Git.** Everything lives on `main`. roz commits only its own files, as often as you like, and never pushes.
- **Plain files.** Every file is markdown you can read and edit by hand; the folder opens as an Obsidian vault.

## Credits

*roz* (Urdu/Persian: day) + *muneem* (the clerk who keeps the ledger). It draws on classic ways of keeping track:

- **The muneem's daybook** (*roznamcha*) and **double-entry bookkeeping**: write once in the daybook, post to the ledgers. Here, the day file is posted to the plate and the pages.
- **Bullet Journal** (Ryder Carroll): rapid logging, one short line per entry, signifiers (the markers and `!`), migrating open items (re-dating with a reason).
- **Getting Things Done** (David Allen): every commitment has an owner and a next step; the *Waiting For* list (Waiting on the plate); the weekly review.
- **Zettelkasten** and **Obsidian**: one home per idea, stable `[[names]]`, backlinks and aliases.
- **Dataview**: `attr:: value` fields for facts on pages.
- **Architecture Decision Records** (Michael Nygard): a decision states its why and the rejected alternative.
- **Interstitial journaling**: a time on every entry.
- **The stand-up**: yesterday, today, blocked, in `/day-start`.

MIT licensed. [Changelog](CHANGELOG.md).
