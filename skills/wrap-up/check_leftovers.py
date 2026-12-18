"""Validate the wrap-up command inventory and render its final-message section."""

import json
import re
import sys


PAGE_ID = r"(?:[a-f0-9]{32}|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})"
TICKET_URL = re.compile(r"https://app\.notion\.com/p/" + PAGE_ID, re.IGNORECASE)


def main():
    try:
        commands = json.load(sys.stdin)
    except ValueError:
        sys.exit("Provide a JSON list of leftover commands, or [] if there are none.")
    if not isinstance(commands, list):
        sys.exit("Provide a JSON list of leftover commands.")

    lines = []
    for number, item in enumerate(commands, start=1):
        if not isinstance(item, dict):
            sys.exit(f"Entry {number} must contain a command label and a ticket URL.")
        command = item.get("command")
        ticket = item.get("ticket")
        if not isinstance(command, str) or not command.strip() or len(command.splitlines()) != 1:
            sys.exit(f"Entry {number} needs a nonempty, single-line command label.")
        if not isinstance(ticket, str) or not TICKET_URL.fullmatch(ticket):
            sys.exit(f"Entry {number} needs the saved Notion ticket's page URL.")
        lines.append(f"- {command.strip()} ([Notion ticket]({ticket}))")

    print("Leftover commands")
    print()
    print("\n".join(lines) if lines else "None.")


if __name__ == "__main__":
    main()
