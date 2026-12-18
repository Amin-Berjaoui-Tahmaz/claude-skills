# Unattended runs

`unattended` is for scheduled runs with nobody watching, such as a daily cloud routine. SKILL.md and fields.md apply, with the limits below, which override them. `unattended preview` writes only the run log, on every path, including failures. It marks each item as proposed, never as written.

## Candidates (no local checkpoint)

Read the run log first. Only live entries count here: preview entries never move the window or carry anything forward. The window starts at the newest complete live entry, minus one day. With none, use the past 2 days.

Before fresh work, reconcile: for every item still marked planned in any live entry, fetch the ticket and compare. If it already has the new value, mark the item written. If it still has the old value, mark it retry. Anything else is a conflict. Then collect, following every cursor and removing duplicates:
1. Tickets marked skipped or retry in the newest complete live entry and in any live entries after it (those runs were interrupted). Take these first. Each run lists, in its own entry, every carry-over it didn't finish, so entries before the newest complete one never need reading for this. If no complete live entry exists yet, take the carry-overs from every live entry.
2. Open tickets whose `Last edited` (a last-edited-time property) falls in the window.
3. Open tickets with blank `Agent readiness`.
4. On Mondays, every open ticket marked `Blocked elsewhere`, because its blocker can change without the ticket being edited.

Open means a Status shown by the Open view. Assess at most 20, in that order, and list the rest as skipped in this run's entry. Don't read or write the local checkpoint from scan.md. Skip values and asks that already match, so rechecking a ticket this job edited writes nothing.

If `Last edited` is missing from the schema, write nothing to tickets. Log the problem and handle it as a failure (below).

## What it may write

Allowed, one property update per ticket, for open tickets only:
- Area, Type, Priority, Agent readiness, Due date and Link, by fields.md.
- Project: send the full existing relation set plus the new entry. If the existing set can't be read completely, skip the addition and log it.
- Title: when it is empty, or to shorten a ticket created inside this run's window by fields.md (with the `Original title:` line added to the top of the body in the same run). Log every other retitle, placeholder titles included, as a proposal.
- The single readiness callout at the top of the body (orange or gray), added, updated or swapped as in SKILL.md.
- The 🤖 page icon on a ticket with `Created by agent` checked and no icon, by SKILL.md.
- The batch relation, and new pages in the batches data source, by SKILL.md "Agent batches". Log each new batch page as a planned item before creating it.

Never:
- Change `Status`. Log each proposed status change.
- Clear readiness or callouts on a ticket that has closed. That cleanup from SKILL.md is off in this mode.
- Touch `⭐`, delete or trash pages, or edit body text other than the callout and the `Original title:` line.
- Call a ticket replaced or superseded by changing it. Log it for the user to decide.

## Order of each write

1. Before touching any ticket, save this run's log entry listing each planned change with the exact old and new values. That includes callout text and relation IDs. If the log can't be written, write nothing to Notion at all and report the failure only in the run output.
2. Right before each ticket write, fetch the ticket again. If it is no longer open, or a value you planned to change differs from the logged old value, skip that ticket and mark it as a conflict in the log.
3. After each write, verify it and mark the item in the log as written or failed. Failed items become retries for the next run.
4. Mark the entry complete only when every item has an outcome.

## Run log

Use the run log page from Setup in SKILL.md (or the one the run prompt names). Each run adds one toggle block at the top, titled `Run <UTC time> · <mode>`. It contains:
- The counts: candidates, assessed, written, skipped.
- Each change as `ticket link: property old → new`, marked planned, written, failed, conflict or proposed.
- Proposed status changes, retitles and supersede calls, each with its reason.
- New or changed asks, with links.
- Skipped tickets and retries for the next run.

Only a live run prunes, after its own entry is complete; a preview run never deletes anything. Keep the 30 newest `Run …` toggles and delete older ones, except the newest complete live entry and any live entry that still holds items marked planned or failed (unresolved retries). Never delete any other block. If the run toggles can't be told apart cleanly, don't prune.

## Failures

In live mode, report a failure in two places. First, as the run's own final output, so the scheduler shows it. Second, if the run log is writable, in Notion: search open tickets for a title starting with `[auto:classify-failed]`. If the search fails or is incomplete, don't create anything. If one exists, append the date and a short error with no secrets to its body. If none exists, create `[auto:classify-failed] Ticket triage run failed` with Status Inbox, Priority Medium, Type Bug, `Created by agent` checked, and the error in the body. Verify the checkbox on the new ticket. Leave it unchanged when appending to an existing ticket. This is a separate exception from the empty-title rule above. It is the only Status write, and the only title on a new page, that this mode may make. In preview, report failures only in the log and the run output.
