---
name: day-end
description: Close the work day in a roz-muneem project - log what is missing, sync facts to pages, write the timeline bullets, commit, and summarise. Use when the owner says day end, wrap up, end of day, or done for today.
---

# /day-end (10 minutes at most)

1. **Missing lines.** Compare what happened in this session (and what the owner tells you) with `roz view day`. Log what is missing with its real time (`--at`). Open threads become `todo` or `owe` lines with a #slug and `on:`.
2. **/sync.** Run the sync skill.
3. **Timeline.** Add 3-5 bullets for today to `timeline/timeline.md` (`- [[YYYY-MM-DD]] …`), built from the day's `!`, `decided`, `done` and `owe` lines; on the last work day of the week also one line for the week. Keep each bullet short.
4. Run `roz day end`. It checks everything, rebuilds the plate and glossary, flags too many Now items and overdue items, and commits the day. Resolve the flags with the owner (re-date, drop, or keep with a reason) and run it again if you changed anything.
5. **Tell the owner** in at most 6 lines: what moved today, what is owed tomorrow and by whom, anything waiting too long.
