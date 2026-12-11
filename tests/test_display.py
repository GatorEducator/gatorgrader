"""Tests for the display module.."""

import json

from gator import display, orchestrate
from gator.exceptions import InvalidCheckArgumentsError, InvalidCheckError


def test_display_welcome_produce_output_line_count(capsys):
    """Check that the display welcome function produces output lines."""
    display.welcome_message()
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "github.com" in captured.out
    assert counted_newlines == 4
    assert captured.err == ""


def test_display_invalid_system_arguments(capsys):
    """Check that the invalid system arguments function produces output lines."""
    display.incorrect_system_arguments_message()
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "Incorrect" in captured.out
    assert counted_newlines == 2
    assert captured.err == ""


def test_display_invalid_system_arguments_with_error(capsys):
    """Check that the invalid system arguments function produces output lines."""
    display.incorrect_system_arguments_message(
        InvalidCheckError([], "TestCheck")
    )
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "Incorrect command-line" in captured.out
    assert "TestCheck" in captured.out
    assert counted_newlines == 3
    assert captured.err == ""


def test_display_invalid_check_arguments(capsys):
    """Check that the invalid check arguments function produces output lines."""
    display.incorrect_check_arguments_message()
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "Incorrect check" in captured.out
    assert counted_newlines == 2
    assert captured.err == ""


def test_display_invalid_check_arguments_with_error(capsys):
    """Check that the invalid check arguments function produces output lines."""
    display.incorrect_check_arguments_message(
        InvalidCheckArgumentsError(
            [], "usage: TestCheck", "TestCheck: some error happened"
        )
    )
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "Incorrect check" in captured.out
    assert "usage:" in captured.out
    assert captured.out.count("TestCheck") == 2
    assert "some error" in captured.out
    assert counted_newlines == 5
    assert captured.err == ""


def test_reminder_produce_output_line_count(capsys):
    """Check that the help reminder function produces output lines."""
    display.help_reminder()
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "--help" in captured.out
    assert counted_newlines == 2
    assert captured.err == ""


def test_display_message_with_newline(capsys):
    """Check that the message function produces output lines."""
    display.message("Example message")
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "Example message" in captured.out
    assert counted_newlines == 2
    assert captured.err == ""


def test_display_message_with_additional_newline(capsys):
    """Check that the message function produces output lines."""
    display.message("Example message\n")
    captured = capsys.readouterr()
    counted_newlines = captured.out.count("\n")
    assert "Example message" in captured.out
    assert counted_newlines == 3
    assert captured.err == ""


def test_display_message_does_not_wrap_long_line(capsys):
    """Check that a long message is not broken apart by wrapping."""
    long_message = "x" * 250
    display.message(long_message)
    captured = capsys.readouterr()
    assert long_message in captured.out
    assert captured.out.count("\n") == 2
    assert captured.err == ""


def test_display_long_json_output_is_parseable(capsys, tmp_path):
    """Check that long JSON output from the command-line survives display."""
    long_directory = "d" * 50
    long_file = "f" * 50 + ".txt"
    directory = tmp_path / long_directory
    directory.mkdir()
    (directory / long_file).write_text("one\ntwo\nthree\nfour\nfive\n")
    original_output_type = orchestrate.OUTPUT_TYPE
    try:
        orchestrate.main_cli(
            [
                "--nowelcome",
                "--json",
                "CountFileLines",
                "--file",
                long_file,
                "--directory",
                str(directory),
                "--count",
                "5",
            ]
        )
    finally:
        orchestrate.OUTPUT_TYPE = original_output_type
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["outcome"] is True
