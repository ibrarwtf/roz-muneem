---
name: day-start
description: Start the work day in a roz-muneem project - what is due, a quick decision on each plate item, what came in since yesterday, and the list for today. Use when the owner says day start, good morning, start the day, or what's on my plate today.
---

# /day-start (5 minutes at most)

1. Run `roz day start`. It checks the project and prints what is due by tomorrow, what is overdue, and the Now and Waiting parts of the plate.
2. **Fix what check reports** that you can fix (an unknown name: `roz name add`; a stale plate: `roz plate`). Ask about the rest.
3. **Catch up.** Read the sources listed in the project's CLAUDE.md, using whatever tools are connected (chat, tickets, mail, calendar, meeting notes), since the last line of the previous work day. If a source is listed but not connected, say so once. Log what matters as `said` lines with the message's own time (`--at`), and any promise in it as an `owe` line. Skip noise.
4. **Plate pass.** For each Now and Waiting item, one call with the owner: keep, do today, later (re-date with `on:` and a reason), or done/dropped. Log each change (`todo`/`owe` with the same #slug, or `done`). Overdue items need a decision.
5. **Today.** A numbered list of at most 5 things for today, from Now and what came in, plus 2-3 stand-up lines (yesterday, today, blocked). Planned calls today: name them.
