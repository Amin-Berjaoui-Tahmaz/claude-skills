---
name: wrap-up
description: End of a coding-agent session in any folder - turn leftover commands into tickets, log real decisions, set the ticket's status, then archive the session. Use only when the user says "wrap up" (or types /wrap-up); never on your own because work looks finished.
---

# Wrap-up

Run every step without asking: "wrap up" means finish the paperwork and archive.

## 0. Setup (fill in once)

Edit this block after installing. If a field is blank, ask the user once and suggest they save the answer here.

- **Tickets:** your tickets database (e.g. a Notion database or data source URL): ___
- **Decisions log:** the page where approved decisions are recorded as table rows (When, Decision, Why), or blank to skip: ___
- **Status pages:** project overview pages to update when something goes live or is dropped, or blank: ___

Batch writes: one call per page. Status and body edits to the same ticket go in as few update calls as the tool allows, and the decisions-log rows go in a single edit with all rows, not one call per row.

1. **Pending checks.** If something is still unverified (PR not merged or deployed, a result not seen yet), name it in the final message.
   - **Leftover commands become tickets.** Review every command the user still needs to run from this session. Keep every command that hasn't been completed or superseded. Create or reuse a ticket in the tickets database (status Ready, type Chore, a link to the PR if applicable). Its body holds the full self-contained command(s), when to run them, what output to expect and what to paste back. Verify the saved page and its contents.
2. **Docs: only when needed.** Skip this step completely if the session decided nothing and nothing went live or was dropped. Fetch only the pages you are going to edit.
   - **Decisions log:** append one row per real decision the user approved (not proposals), at the end of the table: When `<Mon YYYY>`, Decision, Why. Take decisions from the conversation, plus `git log main..HEAD` / `git diff main...HEAD` if code changed.
   - **Status pages:** only if something went live or was dropped.
   - Style: managerial and short (goals, design, decisions), no commands or file paths (those live in the repo README). Apply with targeted edits, never a full-page replace. Don't record a server step as done unless the user pasted proof it ran.
3. **Rules and memory.** If this session added or changed a rule or memory, check where it belongs (global rules, a repo's agent rules, a skill, memory) and merge or move it so it lives in one place.
4. **Run the leftover-command check before archiving.** Pass a JSON array to `check_leftovers.py` beside this skill on stdin (`python3`, or `py -3` on Windows). Include one object per outstanding command with `command` (a short label that identifies the command without copying arguments or secrets) and `ticket` (the verified saved page's URL in the form `https://app.notion.com/p/<page-id>`, without a query string). Commands in the same ticket can share its URL. Pass `[]` only if no commands remain. Include the script's output verbatim in the final message. If the check fails, fix the list and rerun it. If you cannot save or verify a required ticket or run the check successfully, leave the session open and report what blocked wrap-up. (The URL pattern is for Notion; edit `TICKET_URL` in the script for another tracker.)
5. **Ticket.** If the session started from a ticket, close it so the board reads at a glance: Done if the work shipped (a later check lives in its own step-1 ticket, so it doesn't keep this one open), Dropped if you agreed to skip it (one line why in its body). Use Review only when the user still has to read or judge something that has no check ticket, and Ready/Doing only if the work itself is unfinished.
6. **Archive side sessions first.** Tools may be deferred, so search for them by name before deciding none exists. Archive each finished side session or delegated child this session started (merged, verified, or reported done); leave one that still waits on the user or has open work, and name it in the final message. If the app offers no archive tool (e.g. a plain CLI), skip, and say in one line that the user archives in the app. Read each result; if one was refused or failed, say so in one line with the reason.
7. **Final message, then archive this session** as the last call (the conversation ends with its result, so everything the user needs goes in the message before it). With no archive tool, end with "Your step: archive this session in the app". Never claim it archived without a success result.
