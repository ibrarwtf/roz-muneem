---
name: sync
description: Move new fact lines from the day files onto the pages of people and things in a roz-muneem project. Use when the owner says sync, update the facts, or after a burst of new information.
---

# /sync

1. Run `roz sync`. It copies the newest fact line per attribute onto its page and prints each change as `[[name]] attr:: old -> new` (or `(new)`).
2. **Look for contradictions** in what changed: a value that conflicts with another page or a recent `said`/`decided` line, or a guess (`?`) replacing a confirmed value. Name each to the owner in one line. A wrong fact is corrected with a new `fact` line, never by editing the page.
3. Pages may also hold short prose under their heading (how someone works, what a service does). Preferences go in as `prefers::` facts. The owner's own `prefers::` change only when the owner says so (`src: me`).
