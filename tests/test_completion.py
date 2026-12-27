"""Offline completion uses current parser metadata and bundled datasets."""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest

from dkit.commands.completion import candidates


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (["per"], "perms"),
        (["--json", "per"], "perms"),
        (["perms", "--n"], "--names"),
        (["perms", "--names", "SEND_MESSAGES_IN"], "SEND_MESSAGES_IN_THREADS"),
        (["perms", "--names=SEND_MESSAGES_IN"], "--names=SEND_MESSAGES_IN_THREADS"),
        (["perms", "--names", "=", "SEND_MESSAGES_IN"], "SEND_MESSAGES_IN_THREADS"),
        (["perms", "--names", "VIEW_CHANNEL,SEND_M"], "VIEW_CHANNEL,SEND_MESSAGES"),
        (["intents", "GUILDS,GUILD_M"], "GUILDS,GUILD_MESSAGES"),
        (["invite", "--scopes", "applications.comm"], "applications.commands"),
        (["invite", "--scopes=bot,applications.comm"], "--scopes=bot,applications.commands"),
        (["invite", "--perms", "SEND_M"], "SEND_MESSAGES"),
        (["completion", "z"], "zsh"),
    ],
)
def test_candidate_context(words, expected):
    assert expected in candidates(words)


def test_no_match_and_hidden_protocol():
    assert candidates(["perms", "--names", "NOT_REAL"]) == []
    assert candidates(["invite", "--client-id=12"]) == []
    assert "--complete" not in candidates(["completion", "--"])


def test_empty_word_keeps_names_context():
    assert "bot" in candidates(["invite", "--scopes", ""])
    assert "intents" in candidates([])


def test_candidates_read_current_data(monkeypatch):
    from dkit.commands import completion

    monkeypatch.setattr(completion.data, "load", lambda _: {"permissions": [{"name": "NEW_FLAG"}]})
    assert candidates(["perms", "--names", "NEW"]) == ["NEW_FLAG"]


def test_helper_output_and_json(cli):
    result = cli("completion", "--complete", "perms", "--names", "SEND_MESSAGES_IN")
    assert result.exit_code == 0
    assert result.stdout == "SEND_MESSAGES_IN_THREADS\n"
    payload = cli("--json", "completion", "--complete", "intents", "GUILD_MESSAGES").json
    assert "GUILD_MESSAGES" in payload["candidates"]


@pytest.mark.parametrize("shell", ["bash", "zsh", "fish", "powershell"])
def test_script_stdout_and_json(cli, shell):
    result = cli("completion", shell)
    assert result.exit_code == 0
    assert "dkit completion --complete" in result.stdout
    assert "\x1b" not in result.stdout
    assert cli("--json", "completion", shell).json["script"] == result.stdout


def test_powershell_registration(cli, capsys):
    script = cli("completion", "powershell").stdout
    assert "Register-ArgumentCompleter -Native -CommandName dkit" in script
    with pytest.raises(SystemExit) as help_exit:
        cli("completion", "--help")
    assert help_exit.value.code == 0
    assert "powershell" in capsys.readouterr().out
    assert cli("completion", "powershell", "--json").json["script"] == script


def test_missing_shell_is_usage_error(cli):
    with pytest.raises(SystemExit) as unknown:
        cli("completion", "unknown")
    assert unknown.value.code == 2
    assert cli("completion").exit_code == 2
    assert cli("completion", "bash", "--complete", "perms").exit_code == 2


@pytest.mark.parametrize("shell", ["bash", "zsh", "fish", "pwsh"])
@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (["dkit", "per"], "perms"),
        (["dkit", "perms", "--n"], "--names"),
        (["dkit", "perms", "--"], "--json"),
        (["dkit", "snowflake", "--"], "--json"),
        (["dkit", "perms", "--names", "SEND_MESSAGES_IN"], "SEND_MESSAGES_IN_THREADS"),
        (["dkit", "intents", "GUILDS,GUILD_M"], "GUILDS,GUILD_MESSAGES"),
        (["dkit", "invite", "--scopes", ""], "bot"),
        (
            ["dkit", "invite", "--scopes=bot,applications.comm"],
            "--scopes=bot,applications.commands",
        ),
    ],
)
def test_generated_shell_calls_real_helper(cli, tmp_path, shell, words, expected):
    executable = shutil.which(shell)
    if executable is None:
        pytest.skip(f"{shell} unavailable")
    script = tmp_path / ("completion.ps1" if shell == "pwsh" else "completion.sh")
    script.write_text(cli("completion", "powershell" if shell == "pwsh" else shell).stdout)
    shell_words = shlex.join(words)
    if shell == "pwsh":
        harness = (
            ". $env:DKIT_SCRIPT; "
            "$line = $env:DKIT_LINE; "
            "$result = TabExpansion2 $line $line.Length; "
            "$before = $line.Substring(0, $result.ReplacementIndex); "
            "$result.CompletionMatches | ForEach-Object { $before + $_.CompletionText }"
        )
    elif shell == "bash":
        harness = (
            'source "$1"; '
            f"COMP_WORDS=({shell_words}); "
            f"COMP_CWORD={len(words) - 1}; "
            "_dkit_complete; "
            'printf "%s\\n" "${COMPREPLY[@]}"'
        )
    elif shell == "zsh":
        harness = (
            "compdef() { :; "
            "}; "
            "compadd() { shift 2; "
            'printf "%s\\n" "$@"; '
            "}; "
            'source "$1"; '
            f"words=({shell_words}); "
            f"CURRENT={len(words)}; "
            "_dkit_complete"
        )
    else:
        commandline = " ".join(words)
        harness = 'source "$argv[2]"; complete -C ' + shlex.quote(commandline)
    env = {
        **os.environ,
        "PATH": str(Path(os.sys.executable).parent) + os.pathsep + os.environ["PATH"],
    }
    env.update(
        {
            "HOME": str(tmp_path),
            "XDG_CONFIG_HOME": str(tmp_path / "config"),
            "XDG_DATA_HOME": str(tmp_path / "data"),
            "XDG_CACHE_HOME": str(tmp_path / "cache"),
        }
    )
    if shell == "pwsh":
        env.update(DKIT_SCRIPT=str(script), DKIT_LINE=" ".join(words))
        expected = " ".join([*words[:-1], expected])
        args = [executable, "-NoProfile", "-NonInteractive", "-Command", harness]
    else:
        args = [executable, "-c", harness, "test", str(script)]
    result = subprocess.run(
        args,
        env=env,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert expected in result.stdout.splitlines()


@pytest.mark.parametrize("command", ["perms", "snowflake"])
@pytest.mark.parametrize("separator", [(), ("--",)])
@pytest.mark.parametrize("global_flags", [(), ("--json",)])
def test_cli_preserves_bare_double_dash(cli, command, separator, global_flags):
    result = cli(*global_flags, "completion", "--complete", *separator, command, "--")
    assert result.exit_code == 0
    actual = result.json["candidates"] if global_flags else result.stdout.splitlines()
    assert "--json" in actual
    assert command not in actual
    assert actual == candidates([command, "--"])
