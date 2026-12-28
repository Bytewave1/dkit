"""Check the published JSON shapes against the CLI."""

import shlex
from pathlib import Path

import pytest

REFERENCE = Path(__file__).resolve().parents[1] / "docs" / "json-output.md"
TYPES = {
    str: "string",
    int: "integer",
    bool: "boolean",
    list: "array",
    dict: "object",
    type(None): "null",
}


def examples():
    fields = {}
    for line in REFERENCE.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            fields = {}
        elif line.startswith("`") and line.endswith("`"):
            fields = dict(item.split(": ") for item in line.strip("`").split(", "))
        elif line.startswith("- `dkit --json "):
            command = line.split("`")[1]
            yield pytest.param(command, fields, id=command)


@pytest.mark.parametrize(("command", "fields"), list(examples()))
def test_documented_json_fields(cli, command, fields):
    result = cli(*shlex.split(command)[1:])
    assert result.exit_code == 0, result.stderr
    assert {key: TYPES[type(value)] for key, value in result.json.items()} == fields
