"""Test cases for the orchestrate module."""

import json
from unittest.mock import Mock

import pytest

from gator import orchestrate
from gator.checks import check_CountFileWords


@pytest.mark.parametrize(
    "commandline_arguments",
    [
        (
            [
                "--description",
                'invalid description with "quotes"',
                "CountCommits",
                "--count",
                "0",
            ]
        ),
        (
            [
                "--checkerdir",
                "/not/a/real/path",
                "CountCommits",
                "--count",
                "0",
            ]
        ),
    ],
)
def test_main_cli_fails_with_incorrect_system_arguments(
    commandline_arguments, capsys
):
    """Ensure that main_cli fails when given an invalid system configuration."""
    with pytest.raises(SystemExit):
        _ = orchestrate.main_cli(commandline_arguments)
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert captured.err == ""
    assert "Incorrect command-line arguments." in captured.out
    assert counted_newlines == 8


@pytest.mark.parametrize(
    "commandline_arguments",
    [
        (
            [
                "CheckDoesNotExist",
                "--command",
                "WrongCommand",
                "--fragment",
                "NoFragment",
                "--count",
                "0",
            ],
        ),
    ],
)
def test_main_cli_fails_with_nonexistent_check(commandline_arguments, capsys):
    """Ensure that main_cli fails when given an invalid system configuration."""
    with pytest.raises(SystemExit):
        _ = orchestrate.main_cli(commandline_arguments)
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert captured.err == ""
    assert "Incorrect command-line arguments." in captured.out
    assert "is not a valid check." in captured.out
    assert counted_newlines > 8


@pytest.mark.parametrize(
    "commandline_arguments, expected_result",
    [
        (
            [
                "MatchCommandFragment",
                "--command",
                "WrongCommand",
                "--fragment",
                "NoFragment",
                "--count",
                "0",
            ],
            0,
        ),
        (
            [
                "MatchCommandFragment",
                "--command",
                "WrongCommand",
                "--fragment",
                "NoFragment",
                "--count",
                "0",
                "--exact",
            ],
            0,
        ),
        (
            [
                "MatchCommandFragment",
                "--command",
                "WrongCommand",
                "--fragment",
                "NoFragment",
                "--count",
                "1000",
            ],
            1,
        ),
        (
            [
                "MatchCommandFragment",
                "--command",
                "WrongCommand",
                "--fragment",
                "NoFragment",
                "--count",
                "1000",
                "--exact",
            ],
            1,
        ),
        (
            [
                "MatchCommandFragment",
                "--command",
                'echo "CorrectCommand"',
                "--fragment",
                "Corr",
                "--count",
                "1",
            ],
            0,
        ),
        (
            [
                "MatchCommandFragment",
                "--command",
                'echo "CorrectCommand"',
                "--fragment",
                "Corr",
                "--count",
                "2",
                "--exact",
            ],
            1,
        ),
        (
            [
                "MatchCommandFragment",
                "--command",
                'echo "CorrectCommand"',
                "--fragment",
                "Corr",
                "--count",
                "100",
            ],
            1,
        ),
        (
            [
                "MatchCommandFragment",
                "--command",
                'echo "CorrectCommand"',
                "--fragment",
                "Corr",
                "--count",
                "100",
                "--exact",
            ],
            1,
        ),
    ],
)
def test_check_produces_correct_output(
    commandline_arguments, expected_result, capsys
):
    """Ensure that using the check produces output."""
    check_exit_code = orchestrate.main_cli(commandline_arguments)
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert check_exit_code == expected_result
    assert captured.err == ""
    assert captured.out != ""
    assert counted_newlines in (6, 7, 8, 13)
    assert "has exactly" in captured.out or "has at least" in captured.out


@pytest.mark.parametrize(
    "commandline_arguments",
    [
        (
            [
                "ListChecks",
                "--listcheckdoesnothave",
                "--fragment",
                "NoFragment",
                "--count",
                "0",
                "--exact",
            ]
        ),
        (
            [
                "CountCommandOutput",
                "--commanddoesnothave",
                'echo "CorrectCommand"',
                "--count",
                "100",
                "--exact",
            ]
        ),
        (
            [
                "CountCommandOutput",
                "--command",
                'echo "CorrectCommand"',
                "--countdoesnothave",
                "100",
                "--exact",
            ]
        ),
        (
            [
                "CountCommandOutput",
                "--command",
                'echo "CorrectCommand"',
                "--countdoesnothave",
                "100",
                "--exactnotcorrect",
            ]
        ),
    ],
)
def test_check_produces_correct_output_for_incorrect_check_specification(
    capsys, commandline_arguments
):
    """Ensure that using the check produces output."""
    with pytest.raises(SystemExit):
        _ = orchestrate.main_cli(commandline_arguments)
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert captured.err == ""
    assert "Incorrect check arguments." in captured.out
    assert "usage:" in captured.out
    assert counted_newlines in (11, 12)


def test_main_cli_produces_welcome_message(capsys):
    """Ensure that a regular check produces a welcome message."""
    exit_code = orchestrate.main_cli(
        [
            "CountCommits",
            "--count",
            "0",
        ],
    )
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert exit_code == 0
    assert counted_newlines in (6, 7)
    assert "GatorGrader" in captured.out
    assert captured.err == ""


def test_main_cli_produces_no_welcome_message(capsys):
    """Ensure that a regular check produces a no welcome message when requested."""
    exit_code = orchestrate.main_cli(
        [
            "--nowelcome",
            "CountCommits",
            "--count",
            "0",
        ],
    )
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert exit_code == 0
    assert counted_newlines in (2, 3)
    assert "GatorGrader" not in captured.out
    assert captured.err == ""


def test_validate_only_checks_arguments_without_running_checker(
    monkeypatch, capsys
):
    """Valid checker arguments succeed without invoking the checker action."""

    def unexpected_action(*_args):
        raise AssertionError("validate-only must not execute checker code")

    monkeypatch.setattr(check_CountFileWords, "act", unexpected_action)
    monkeypatch.setattr(check_CountFileWords, "parse", unexpected_action)
    exit_code = orchestrate.main_cli(
        [
            "--validate-only",
            "--nowelcome",
            "CountFileWords",
            "--file",
            "README.md",
            "--directory",
            ".",
            "--count",
            "10",
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "CountFileWords arguments are valid" in captured.out
    assert captured.err == ""


def test_validate_only_reports_invalid_checker_arguments(capsys):
    """Invalid checker arguments use the existing argument-error path."""
    with pytest.raises(SystemExit) as error:
        orchestrate.main_cli(
            [
                "--validate-only",
                "--nowelcome",
                "CountFileWords",
                "--file",
                "README.md",
                "--directory",
                ".",
                "--count",
                "not-an-integer",
            ]
        )

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert "Incorrect check arguments." in captured.out
    assert "invalid int value" in captured.out
    assert captured.err == ""


def test_validate_only_rejects_negative_counts(capsys):
    """Counts must be non-negative even when argparse accepts the integer."""
    with pytest.raises(SystemExit) as error:
        orchestrate.main_cli(
            [
                "--validate-only",
                "--nowelcome",
                "CountFileWords",
                "--file",
                "README.md",
                "--directory",
                ".",
                "--count",
                "-1",
            ]
        )

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert "count must be a non-negative integer" in captured.out
    assert captured.err == ""


def test_validate_only_rejects_invalid_regular_expressions(capsys):
    """Regular expression syntax is validated without matching file contents."""
    with pytest.raises(SystemExit) as error:
        orchestrate.main_cli(
            [
                "--validate-only",
                "--nowelcome",
                "MatchFileRegex",
                "--file",
                "README.md",
                "--directory",
                ".",
                "--regex",
                "(",
                "--count",
                "0",
            ]
        )

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert "invalid regular expression" in captured.out
    assert captured.err == ""


def test_validate_only_distinguishes_existing_targets_from_entity_matching(
    capsys,
):
    """Existing paths are reported without evaluating whether entities match."""
    exit_code = orchestrate.main_cli(
        [
            "CountFileWords",
            "--file",
            "README.md",
            "--directory",
            ".",
            "--count",
            "100000",
            "--validate-only",
            "--nowelcome",
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    output = " ".join(captured.out.split())
    assert "would run CountFileWords" in output
    assert "1 file target(s) exist" in output
    assert "matching entities were not evaluated" in output
    assert "No checker action was run" in output
    assert captured.err == ""


def test_validate_only_rejects_missing_file_target(tmp_path, capsys):
    """A missing file is distinct from an existing file with no matching data."""
    with pytest.raises(SystemExit) as error:
        orchestrate.main_cli(
            [
                "--validate-only",
                "--nowelcome",
                "CountFileWords",
                "--file",
                "missing.md",
                "--directory",
                str(tmp_path),
                "--count",
                "0",
            ]
        )

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert "file target is missing (no matching file)" in captured.out
    assert captured.err == ""


def test_validate_only_reports_missing_checker_dependency(monkeypatch, capsys):
    """Missing plugin imports are reported as dependency validation errors."""

    def missing_dependency(*_args):
        error = ModuleNotFoundError("No module named 'checker_dependency'")
        error.name = "checker_dependency"
        raise error

    monkeypatch.setattr(orchestrate.checkers, "load_check", missing_dependency)
    with pytest.raises(SystemExit) as error:
        orchestrate.main_cli(
            [
                "--validate-only",
                "--nowelcome",
                "CountCommits",
                "--count",
                "0",
            ]
        )

    captured = capsys.readouterr()
    assert error.value.code == 2
    assert "Required checker dependency is unavailable" in captured.out
    assert "checker_dependency" in captured.out
    assert captured.err == ""


def test_validate_only_json_skips_command(tmp_path, monkeypatch, capsys):
    """Validate the command, then run it normally to verify its side effect."""
    monkeypatch.chdir(tmp_path)
    marker = tmp_path / "marker.txt"
    command = ["ExecuteCommand", "--command", "echo checked > marker.txt"]
    exit_code = orchestrate.main_cli(
        [
            "--validate-only",
            "--json",
            "--description",
            "Write [marker]",
            *command,
        ]
    )
    captured = capsys.readouterr()
    result = json.loads(captured.out)
    assert exit_code == 0
    assert result["outcome"] is True
    assert result["check"] == "Write [marker]"
    assert "No checker action was run" in result["diagnostic"]
    assert captured.err == ""
    assert not marker.exists()

    assert orchestrate.main_cli(command) == 0
    assert marker.read_text().strip() == "checked"


@pytest.mark.parametrize(
    "commandline_arguments, diagnostic",
    [
        (
            ["CountCommits", "--count", "-1"],
            "count must be a non-negative integer",
        ),
        (["UnknownChecker"], "UnknownChecker is not a valid check"),
        (["--checkerdir", "missing-checks", "CountCommits"], "--checkerdir"),
        (["--description", "", "CountCommits"], "--description"),
    ],
)
def test_validate_only_json_errors(commandline_arguments, diagnostic, capsys):
    """Return one JSON report and exit code 2 for invalid arguments."""
    with pytest.raises(SystemExit) as error:
        orchestrate.main_cli(
            ["--validate-only", "--json", *commandline_arguments]
        )
    captured = capsys.readouterr()
    result = json.loads(captured.out)
    assert error.value.code == 2
    assert result["outcome"] is False
    assert diagnostic in result["diagnostic"]
    assert captured.err == ""


@pytest.mark.parametrize(
    "parser_error, diagnostic",
    [
        (None, "checker get_parser must return an ArgumentParser"),
        (
            ModuleNotFoundError(name="checker_dependency"),
            "Required checker dependency is unavailable: checker_dependency",
        ),
    ],
)
def test_validate_only_json_reports_checker_parser_errors(
    parser_error, diagnostic, monkeypatch, capsys
):
    """Report a checker parser failure in the same JSON format."""
    monkeypatch.setattr(
        check_CountFileWords,
        "get_parser",
        Mock(return_value=None, side_effect=parser_error),
    )
    with pytest.raises(SystemExit) as error:
        orchestrate.main_cli(["--validate-only", "--json", "CountFileWords"])
    captured = capsys.readouterr()
    assert error.value.code == 2
    assert json.loads(captured.out) == {
        "check": "CountFileWords",
        "outcome": False,
        "diagnostic": diagnostic,
    }
    assert captured.err == ""
