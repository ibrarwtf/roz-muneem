# Changelog

All notable changes. Versions follow [semantic versioning](https://semver.org); the project schema number in `roz.toml` changes only with an upgrade path.

## [Unreleased]
- README: a one-line pitch, credits for the ideas it draws on, and a much shorter text; diagrams of the flow, a day line and a day; how to connect your tools and adapt the skills.
- `roz init` adds a Sources section to CLAUDE.md; day-start reads it.

## [0.1.0] - 2026-12-31
- Spec v0.1 (schema 1): day files, the line, seven markers, names with types, pages with `attr:: value` facts, open items with `#slug`, generated plate and glossary.
- `roz` command: init, log, check, name, view, sync, plate, glossary, commit, day, hook.
- Claude Code plugin and marketplace in this repo: the `roz` command, hooks (session start, pre-compact, stop) and skills (day-start, day-end, sync, weekly-review).
- Example project `examples/northwind`.
