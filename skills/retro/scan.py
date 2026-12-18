"""Collect raw material for the monthly retro from Claude Code and Codex transcripts.

Usage: py -I scan.py SINCE OUTDIR   (SINCE = YYYY-MM-DD)

Writes OUTDIR/messages.md (every message you typed since SINCE, oldest first)
and prints counts: sessions, messages, skill uses, MCP calls per server, and
global skills with no use. Read-only on the transcripts.
"""
import json
import sys
from collections import Counter
from itertools import chain
from pathlib import Path

CLAUDE = Path.home() / ".claude"
CODEX = Path.home() / ".codex"


def user_text(msg) -> str:
    c = msg.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(b.get("text", "") for b in c
                         if isinstance(b, dict) and b.get("type") == "text")
    return ""


def codex_messages(since, mcp, seen):
    files = chain((CODEX / "sessions").glob("*/*/*/rollout-*.jsonl"),
                  (CODEX / "archived_sessions").glob("rollout-*.jsonl"))
    for path in files:
        sid = None
        with path.open(encoding="utf-8", errors="replace") as lines:
            for line in lines:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                payload = record.get("payload")
                if not isinstance(payload, dict):
                    continue
                if record.get("type") == "session_meta":
                    source = payload.get("source")
                    if isinstance(source, dict) and "subagent" in source:
                        break
                    sid = payload.get("id")
                    project = Path(payload.get("cwd") or "scratch").name
                    continue
                ts = record.get("timestamp", "")
                if not sid or ts[:10] < since or record.get("type") != "event_msg":
                    continue
                # Completed items omit injected context present in response_item.
                if payload.get("type") != "item_completed":
                    continue
                item = payload.get("item") or {}
                if item.get("type") == "McpToolCall":
                    key = ("codex", item.get("id"))
                    if item.get("server") and key not in seen:
                        seen.add(key)
                        mcp[item["server"]] += 1
                elif item.get("type") == "UserMessage":
                    text = user_text(item).strip()
                    if text.startswith("[T3 Code:") and "not the user.]" in text.split("\n", 1)[0]:
                        continue
                    if text:
                        yield ts, project, sid, text


def scan(since: str, outdir: Path) -> None:
    msgs, skills, mcp, sessions, seen = [], Counter(), Counter(), set(), set()
    # Top-level *.jsonl only: subagent transcripts live in subfolders.
    for f in (CLAUDE / "projects").glob("*/*.jsonl"):
        project = "scratch" if "scratch-workspaces" in f.parent.name else f.parent.name
        for line in f.open(encoding="utf-8", errors="replace"):
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = d.get("timestamp", "")
            if ts[:10] < since or not isinstance(d.get("message"), dict):
                continue
            if d.get("type") == "user" and not d.get("isMeta"):
                text = user_text(d["message"]).strip()
                if "<command-name>" in text:  # typed slash command = skill use
                    name = text.split("<command-name>")[1].split("<")[0].lstrip("/")
                    if (ts, name) not in seen:
                        seen.add((ts, name))
                        skills[name] += 1
                    continue
                if not text or text.startswith("<"):  # reminders, tool output
                    continue
                sid = d.get("sessionId", "")
                sessions.add(("claude", sid))
                msgs.append((ts, project, f"claude:{sid[:8]}", text))
            elif d.get("type") == "assistant":
                for b in d["message"].get("content") or []:
                    if not isinstance(b, dict) or b.get("type") != "tool_use" \
                            or b.get("id") in seen:
                        continue
                    seen.add(b.get("id"))
                    name = b.get("name", "")
                    if name == "Skill":
                        skills[str(b.get("input", {}).get("skill"))] += 1
                    elif name.startswith("mcp__"):
                        mcp[name.split("__")[1]] += 1

    for ts, project, sid, text in codex_messages(since, mcp, seen):
        sessions.add(("codex", sid))
        msgs.append((ts, project, f"codex:{sid[:8]}", text))

    # Forked/resumed sessions copy earlier history within a provider.
    msgs = sorted({(s.partition(":")[0], ts, text): (ts, p, s, text)
                   for ts, p, s, text in msgs}.values())
    outdir.mkdir(parents=True, exist_ok=True)
    with (outdir / "messages.md").open("w", encoding="utf-8") as out:
        for ts, project, sid, text in msgs:
            out.write(f"### {ts[:16]} {project} {sid}\n{text[:1500]}\n\n")

    print(f"since {since}: {len(sessions)} sessions, {len(msgs)} typed messages")
    print("skill uses:", dict(skills.most_common()) or "none")
    print("mcp calls per server:", dict(mcp.most_common()) or "none")
    local = [p.name for p in (CLAUDE / "skills").glob("*")
             if (p / "SKILL.md").exists()]
    print("global skills never used (Claude Code only, Codex not counted):",
          [s for s in local if not any(k.split(":")[-1] == s for k in skills)])
    print(f"messages written to {outdir / 'messages.md'}")


if __name__ == "__main__":
    scan(sys.argv[1], Path(sys.argv[2]))
