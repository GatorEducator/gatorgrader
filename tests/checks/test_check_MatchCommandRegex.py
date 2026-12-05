"""Tests for MatchCommandRegex's input and verification of command-line arguments."""

import pytest
import os
import sys

from unittest.mock import patch

from gator import arguments
from gator import report
from gator.exceptions import InvalidCheckArgumentsError
from gator.checks import check_MatchCommandRegex


@pytest.mark.parametrize(
    "commandline_arguments",
    [
        ([]),
        (["--countWRONG", "5"]),
        (["--count", "5", "--regexWRONG", "hi"]),
        (["--count", "5", "--regexWRONG", "hi", "--exact"]),
        (["--count", "5", "--regexWRONG"]),
        (["--exact"]),
    ],
)
def test_optional_commandline_arguments_cannot_parse(commandline_arguments, capsys):
    """Check that incorrect optional command-line arguments check correctly."""
    with pytest.raises(InvalidCheckArgumentsError) as excinfo:
        _ = check_MatchCommandRegex.parse(commandline_arguments)
    captured = capsys.readouterr()
    # there is no standard output or error
    assert captured.err == ""
    assert captured.out == ""
    assert excinfo.value.check_name == "MatchCommandRegex"
    assert excinfo.value.usage
    assert excinfo.value.error


@pytest.mark.parametrize(
    "commandline_arguments",
    [
        (["--command", "run_command_first", "--regex", "regex", "--count", "5"]),
        (["--command", "run_command_first", "--regex", "regex*", "--count", "5"]),
        (["--command", "run_command_first", "--regex", "regex+", "--count", "5"]),
        (["--command", "run_command_first", "--regex", "(regex)+", "--count", "5"]),
        (["--command", "run_command_second", "--regex", "regex", "--count", "5"]),
        (
            [
                "--command",
                "run_command_first",
                "--regex",
                "regex",
                "--count",
                "5",
                "--exact",
            ]
        ),
        (
            [
                "--command",
                "run_command_second",
                "--regex",
                "regex",
                "--count",
                "5",
                "--exact",
            ]
        ),
    ],
)
def test_required_commandline_arguments_can_parse(commandline_arguments, not_raises):
    """Ensure that correct optional command-line arguments check correctly."""
    with not_raises(InvalidCheckArgumentsError):
        _ = check_MatchCommandRegex.parse(commandline_arguments)


@pytest.mark.parametrize(
    "regex, reason",
    [("(", "unterminated subpattern"), ("*hello", "nothing to repeat"), (r"\q", "bad escape")],
)
def test_act_rejects_invalid_regex(regex, reason, monkeypatch):
    """Reject malformed patterns before executing the command."""
    args = ["--command", "echo hello", "--regex", regex, "--count", "0"]
    monkeypatch.setattr(
        "gator.invoke.invoke_all_command_regex_checks",
        lambda *args: pytest.fail("The command check ran with an invalid pattern"),
    )
    with pytest.raises(InvalidCheckArgumentsError) as excinfo:
        check_MatchCommandRegex.act(None, args)
    error = excinfo.value.error
    assert repr(regex) in error
    assert "not a valid regular expression" in error
    assert reason in error
    assert "Found -1 match(es)" not in error


@pytest.mark.parametrize(
    "commandline_arguments, expected_result",
    [
        (
            [
                "MatchCommandRegex",
                "--command",
                "WrongCommand",
                "--regex",
                "Noregex",
                "--count",
                "0",
            ],
            True,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                "WrongCommand",
                "--regex",
                "(regex)*",
                "--count",
                "1",
            ],
            True,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                "WrongCommand",
                "--regex",
                "(regex)+",
                "--count",
                "1",
            ],
            False,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                "WrongCommand",
                "--regex",
                "Noregex",
                "--count",
                "0",
                "--exact",
            ],
            True,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                "WrongCommand",
                "--regex",
                "Noregex",
                "--count",
                "1000",
            ],
            False,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                "WrongCommand",
                "--regex",
                "Noregex",
                "--count",
                "1000",
                "--exact",
            ],
            False,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                'echo "CorrectCommand"',
                "--regex",
                "Corr",
                "--count",
                "1",
            ],
            True,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                'echo "CorrectCommand"',
                "--regex",
                "Corr",
                "--count",
                "2",
                "--exact",
            ],
            False,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                'echo "CorrectCommand"',
                "--regex",
                "Corr",
                "--count",
                "100",
            ],
            False,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                'echo "CorrectCommand"',
                "--regex",
                "Corr",
                "--count",
                "100",
                "--exact",
            ],
            False,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                'echo "CorrectCommand"',
                "--regex",
                "(Corr)*",
                "--count",
                "100",
                "--exact",
            ],
            False,
        ),
        (
            [
                "MatchCommandRegex",
                "--command",
                'echo "CorrectCommand"',
                "--regex",
                "(Corr)+",
                "--count",
                "100",
                "--exact",
            ],
            False,
        ),
    ],
)
def test_act_produces_output(commandline_arguments, expected_result, load_check):
    """Ensure that using the check produces output."""
    testargs = [os.getcwd()]
    with patch.object(sys, "argv", testargs):
        parsed_arguments, remaining_arguments = arguments.parse(commandline_arguments)
        args_verified = arguments.verify(parsed_arguments)
        assert args_verified is True
        check = load_check(parsed_arguments)
        check_result = check.act(parsed_arguments, remaining_arguments)
        # check the result
        assert check_result is expected_result
        # check the contents of the report
        assert report.get_result() is not None
        assert len(report.get_result()["check"]) > 1
        assert report.get_result()["outcome"] is expected_result
        if expected_result:
            assert report.get_result()["diagnostic"] == ""
        else:
            assert report.get_result()["diagnostic"] != ""
