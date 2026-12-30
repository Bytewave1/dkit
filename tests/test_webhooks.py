"""Tests for the offline webhook object type reference."""

from __future__ import annotations

import pytest

EXPECTED = [
    (1, "Incoming", "Incoming Webhooks can post messages to channels with a generated token"),
    (
        2,
        "Channel Follower",
        "Channel Follower Webhooks are internal webhooks used with Channel Following "
        "to post new messages into channels",
    ),
    (3, "Application", "Application webhooks are webhooks used with Interactions"),
]


def test_all_types(cli) -> None:
    text = cli("webhooks")
    assert text.exit_code == 0
    assert "Webhook object types" in text.stdout
    assert all(name in text.stdout for _, name, _ in EXPECTED)
    result = cli("--json", "webhooks")
    assert result.exit_code == 0
    assert result.json["mode"] == "all"
    assert result.json["count"] == 3
    assert [
        (entry["value"], entry["name"], entry["description"])
        for entry in result.json["webhook_types"]
    ] == EXPECTED
    assert "webhook.mdx" in result.json["source"]["source"]


@pytest.mark.parametrize(("value", "name", "description"), EXPECTED)
def test_each_lookup(cli, value, name, description) -> None:
    for key in (str(value), name.lower()):
        result = cli("--json", "webhooks", key)
        assert result.exit_code == 0
        record = result.json
        assert record["mode"] == "lookup"
        assert (record["value"], record["name"], record["description"]) == (
            value,
            name,
            description,
        )
    result = cli("webhooks", str(value))
    assert name in result.stdout and description in result.stdout


@pytest.mark.parametrize(
    ("query", "values"), [("2", [2]), ("follower", [2]), ("token", [1]), ("none", [])]
)
def test_search(cli, query, values) -> None:
    result = cli("--json", "webhooks", "--search", query)
    assert result.exit_code == 0
    assert result.json["mode"] == "search"
    assert result.json["count"] == len(values)
    assert [entry["value"] for entry in result.json["webhook_types"]] == values


@pytest.mark.parametrize(
    ("args", "hint"),
    [
        (("9",), "run 'dkit webhooks' to list every known webhook object type"),
        (("invalid",), "run 'dkit webhooks' to list every known webhook object type"),
        (("0xZZ",), "pass a decimal number, or a 0x-prefixed hexadecimal number"),
        (("1", "--search", "in"), "run 'dkit webhooks' to list every known webhook object type"),
        (("--search", " "), "example: dkit webhooks --search token"),
    ],
)
def test_invalid(cli, args, hint) -> None:
    result = cli("webhooks", *args)
    assert result.exit_code == 2
    assert result.stderr.startswith("error:")
    assert hint in result.stderr
