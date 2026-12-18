"""Run with py -I test_scan.py. Only synthetic transcripts are read."""
import io
import json
import runpy
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def write(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(map(json.dumps, records)) + "\n{", encoding="utf-8")


def event(item, date="2026-12-01"):
    return {"timestamp": date + "T12:00:00Z", "type": "event_msg",
            "payload": {"type": "item_completed", "item": item}}


def message(text):
    return {"type": "UserMessage", "content": [{"type": "text", "text": text}]}


with TemporaryDirectory() as tmp, patch.object(Path, "home", return_value=Path(tmp)):
    root = Path(tmp)
    scan = runpy.run_path(str(Path(__file__).with_name("scan.py")))["scan"]
    claude = root / ".claude/projects/demo/chat.jsonl"
    write(claude, [{"timestamp": "2026-12-01T12:00:00Z", "type": "user",
                    "sessionId": "abcdefgh1", "message": {"content": "shared"}}])
    meta = {"type": "session_meta", "timestamp": "2026-11-30T00:00:00Z",
            "payload": {"id": "abcdefgh1", "cwd": "/work/demo", "source": "vscode"}}
    active = root / ".codex/sessions/2026/11/30"
    call = event({"type": "McpToolCall", "id": "1", "server": "notes"})
    write(active / "rollout-main.jsonl", [
        meta, event(message("old"), "2026-11-30"), event(message("shared")),
        event(message("[T3 Code: agent sent this message, not the user.]\nrelay")),
        call, call, event(message("shared")),
    ])
    write(active / "rollout-child.jsonl", [
        dict(meta, payload=dict(meta["payload"], source={"subagent": {"other": "guardian"}})),
        event(message("child")),
    ])
    write(root / ".codex/archived_sessions/rollout-old.jsonl", [
        dict(meta, payload=dict(meta["payload"], id="archived1")),
        event(message("later"), "2026-12-02"),
    ])
    output = io.StringIO()
    with redirect_stdout(output):
        scan("2026-12-01", root)
    assert "3 sessions, 3 typed messages" in output.getvalue(), output.getvalue()
    assert "mcp calls per server: {'notes': 1}" in output.getvalue()
    assert (root / "messages.md").read_text(encoding="utf-8") == (
        "### 2026-12-01T12:00 demo claude:abcdefgh\nshared\n\n"
        "### 2026-12-01T12:00 demo codex:abcdefgh\nshared\n\n"
        "### 2026-12-02T12:00 demo codex:archived\nlater\n\n"
    )
print("retro scan OK")
