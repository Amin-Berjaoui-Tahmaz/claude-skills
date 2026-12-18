---
name: retro
description: Monthly review of your agent setup - which instructions are followed, repeated asks, unused skills and connectors, stale memory - then prune with your OK and clean up old archived sessions. Use only when the user says "retro" or types /retro, or starts from the monthly retro ticket.
---

# Monthly agent retro

Goal: find out whether the setup (global rules, skills, hooks, memory, connectors) helps, and shrink it. This skill only proposes: nothing is removed, edited or deleted without the user's OK on that exact item.

## 0. Setup (fill in once)

Edit this block after installing. If a field is blank, ask the user once and suggest they save the answer here.

- **Tickets:** where retro tickets live (e.g. a Notion database or data source URL): ___
- **Global rules file:** the file your agents load as global instructions (e.g. `~/.claude/CLAUDE.md`): ___
- **Memory index:** the index file of your agent memory, if any: ___
- **First run baseline:** date and link of the first retro (or blank for none): ___

## 1. Window and scan

- **Window:** from the last retro's date to today. The last run is the newest "Monthly agent retro" ticket in the tickets database with a Result section. First run: use the baseline above, or the last 30 days.
- Fetch the last retro ticket (or the baseline) once, early. No other ticket reads.
- Run the scan into a scratch folder (read-only on transcripts):
  `python -I <skill-dir>/scan.py <SINCE> <scratch>/retro` (on Windows, `py -I`)
  It reads Claude Code and Codex transcripts in your home folder, prints counts and writes every message you typed to `messages.md`. Archived sessions are included as long as they aren't deleted, which is why step 7 comes last. Sessions from other tools are unseen: count them as unseen, not as unused skills or rules.
- `messages.md` can be large: if it is over ~150k characters, give it to one read-only subagent with steps 1 and 2 of the checklist as its brief, and ask for counts with quotes (under 15 words each).
- Self-check for the scanner: `python -I <skill-dir>/test_scan.py` (synthetic transcripts only).

## Checklist

1. **Repeated asks.** Rules or corrections the user had to say more than once in the window. Count each with 1-2 short quotes. Re-check every pattern from the last retro: up, down or gone, with counts.
2. **Instructions followed?** For each rule in the global rules file: followed / broken (quote the example) / never came up. A rule broken twice moves one step down the ladder (global rules → skill step → hook); propose where. A rule that never came up in two retros in a row is a removal candidate.
3. **Skills.** From the scan's "skill uses" (Claude Code transcripts only: the scan can't see Codex skill use, so a skill the user also runs in Codex is "unseen", never a removal candidate on this count): skills (global and plugin, from the available-skills list in your context) that never fired → removal candidates. A skill that fired but went wrong (the user corrected it) → name the failure and propose the fix.
4. **Connectors and MCPs.** Servers from the deferred/loaded tool list with zero calls in "mcp calls per server" → removal candidates. Say what each one is for before suggesting removal.
5. **Memory.** Read the memory index and the files it lists. As a proposal, list stale, duplicate, or already-in-global-rules entries; apply only what the user approves.
6. **Prompt audit.** Lines in the global rules and global skills that a current model no longer needs, or that say the same thing twice. Report the always-loaded size: words in the global rules file + every memory index + skill descriptions, and compare with last month.
7. **Archived sessions (last).** Only after the findings are written to the ticket: list archived sessions whose last activity is before this retro's window end, as a count plus the oldest and newest date. Deleting a session can't be undone, and it removes the transcript the next retro would read, so only sessions this retro covered qualify. Delete only on the user's explicit yes for that list; if they hesitate, keep them. If your app has no session tool, skip this step and say so.

## Output

- **To the user, in chat:** verdict first (better / same / worse than last month, one line), then the removal candidates. Each candidate on its own line: what, why, where it moves to or "delete". Wait for their OK per item, then apply. Commit removals one concern per commit (`chore(skills): remove <name>`) if the setup is in git.
- **To the tickets database, one update call at the end:** the month's retro ticket gets a "Result <Mon YYYY>" section (pattern counts, broken rules, what was removed, what moved down the ladder, always-loaded size). Status Review. Then create next month's ticket titled "Monthly agent retro <next month>", whose body links this one.
- Fixes that need real work (a hook to write, a skill to repair) become their own tickets, not part of the retro.
