"""Look up Discord webhook object types without accessing Discord."""

from __future__ import annotations

import argparse
from typing import Any

from dkit.core import data
from dkit.core.errors import UsageError
from dkit.core.output import Printer
from dkit.core.parse import looks_like_int, normalise_name, parse_int
from dkit.core.registry import Command

HINT_ALL = "run 'dkit webhooks' to list every known webhook object type"


def add_arguments(parser: argparse.ArgumentParser) -> None:
    """Register lookup and search arguments."""
    parser.add_argument("value", metavar="TYPE", nargs="?", help="type number or name")
    parser.add_argument("--search", metavar="TEXT", help="search type, name or description")


def run(args: argparse.Namespace, out: Printer) -> dict[str, Any]:
    """List, search or look up webhook object types."""
    entries = data.load("webhook_types")["webhook_types"]
    source = data.provenance("webhook_types")
    if args.value is not None:
        if args.search is not None:
            raise UsageError("a value cannot be combined with --search", hint=HINT_ALL)
        raw = args.value.strip()
        if looks_like_int(raw):
            value = parse_int(raw, what="webhook type")
            match = next((entry for entry in entries if entry["value"] == value), None)
        else:
            name = normalise_name(raw)
            match = next(
                (entry for entry in entries if normalise_name(entry["name"]) == name), None
            )
        if match is None:
            raise UsageError(f"unknown webhook type: {raw!r}", hint=HINT_ALL)
        out.heading("Webhook object type")
        out.field("Name", match["name"])
        out.field("Value", match["value"])
        out.field("Description", match["description"])
        return {"mode": "lookup", **match, "source": source}

    payload: dict[str, Any] = {"mode": "all"}
    if args.search is not None:
        query = args.search.strip()
        if not query:
            raise UsageError("no search text given", hint="example: dkit webhooks --search token")
        needle = query.casefold()
        entries = [
            entry
            for entry in entries
            if needle in str(entry["value"])
            or needle in entry["name"].casefold()
            or needle in entry["description"].casefold()
        ]
        payload.update(mode="search", query=query)

    out.heading(f"Webhook object types ({len(entries)})")
    for entry in entries:
        out.line(f"  {entry['value']}  {entry['name']}  {entry['description']}")
    return {**payload, "count": len(entries), "webhook_types": entries, "source": source}


COMMAND = Command(
    name="webhooks",
    help="look up Discord webhook object types",
    description="List, search or look up webhook object types (not outgoing webhook events).",
    add_arguments=add_arguments,
    run=run,
    epilog="examples:\n  dkit webhooks\n  dkit webhooks 1\n  dkit --json webhooks --search token",
)
