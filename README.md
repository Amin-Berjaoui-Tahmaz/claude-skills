# Claude skills

Agent skills I actually use with [Claude](https://claude.com) (Claude Code and claude.ai).
Each one is a folder under [`skills/`](skills) with a `SKILL.md` that tells Claude how to do one job well.

## Install

**Claude Code**

```
/plugin marketplace add Amin-Berjaoui-Tahmaz/claude-skills
/plugin install amin-skills@amin-skills
```

**claude.ai**: zip a skill folder (e.g. `skills/flight-deal-finder`) and upload it under Settings → Capabilities → Skills.

## Skills

| Skill | What it does |
|---|---|
| [buy-research](skills/buy-research) | Turns "which X should I buy?" into a verdict-first pick: sizes the research to the stakes (quick / standard / deep), weighs lab tests and long-term owner reports over affiliate listicles, and compares landed prices across local, cross-border and China-direct shops. |
| [flight-deal-finder](skills/flight-deal-finder) | Finds the cheapest flights across several origin airports and date windows under hard constraints (max stops, duration, layover, no self-transfer), prices every mix-and-match airport pairing plus cabin-bag and flexible fares, and delivers a visual dashboard. |
| [classify-tickets](skills/classify-tickets) | Triages a Notion tickets board: fills Area, Type, Priority and Status from each ticket's body, decides whether an agent can finish it or it needs your input, keeps one "ask" callout per ticket, and groups agent-ready tickets into batches. Has a safe unattended mode for scheduled runs. |
| [retro](skills/retro) | Monthly review of your agent setup: scans Claude Code and Codex transcripts for repeated asks, rules that are broken or never used, idle skills and MCP servers, and stale memory, then proposes what to cut, one item at a time. |
| [wrap-up](skills/wrap-up) | Ends a coding-agent session cleanly: turns commands you still have to run into tickets (with a script that checks none are lost), logs approved decisions, sets the ticket's status and archives the session. |

The last three expect a Notion tickets database; each has a short "Setup (fill in once)" block at the top of its `SKILL.md`.

<!-- Add a screenshot: docs/flight-deal-finder.png -->

## License

MIT
