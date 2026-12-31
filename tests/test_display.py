"""Tests for the display module.."""

import json
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace

import pytest
from rich.text import Text

from gator import display, grader_cli, report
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


@pytest.fixture
def essay_dir(tmp_path, monkeypatch):
    """Set up the two-word input for CountFileWords."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "essay.md").write_text("hello there\n", encoding="utf-8")
    return tmp_path


@pytest.mark.parametrize("encoding", ["ascii", "cp1252", "utf-8"])
@pytest.mark.parametrize("welcome", [True, False])
@pytest.mark.parametrize("count", [1, 3])
def test_cli_status_markers(essay_dir, capsys, encoding, welcome, count):
    """Keep check results and diagnostics readable on redirected stdout."""
    success, failure, arrow = (
        ("✔", "✘", "➔") if encoding == "utf-8" else ("OK", "FAIL", "->")
    )
    flags = [] if welcome else ["--nowelcome"]
    args = ["CountFileWords", "--file", "essay.md", "--directory", "."]
    output = essay_dir / "result.txt"
    with (
        output.open("w", encoding=encoding) as stream,
        redirect_stdout(stream),
    ):
        code = grader_cli([*flags, *args, "--count", str(count)])
        assert stream.encoding == encoding
        assert stream.errors == "strict"

    text = output.read_text(encoding=encoding)
    if welcome:
        assert f"{success} GatorGrader:" in text
    else:
        assert "GatorGrader:" not in text
    assert capsys.readouterr() == ("", "")
    if count == 1:
        assert code == 0
        assert f"{success} The essay.md" in text
    else:
        assert code == 1
        assert f"{failure} The essay.md" in text
        assert f"{arrow} Found 2 word(s)" in text


def test_display_without_encoding():
    """Allow redirection to a writer without encoding metadata."""
    buffer = StringIO()
    writer = SimpleNamespace(write=buffer.write, flush=buffer.flush)
    with redirect_stdout(writer):
        display.welcome_message()
        display.message("✘ Check failed")
        display.message(Text("Details"))
    assert "OK GatorGrader:" in buffer.getvalue()
    assert "FAIL Check failed" in buffer.getvalue()
    assert "Details" in buffer.getvalue()


def test_display_json_on_ascii_stream(tmp_path):
    """Leave escaped Unicode in machine-readable reports intact."""
    result = report.create_result("✔", False, "➔")
    output = tmp_path / "result.json"
    with output.open("w", encoding="ascii") as stream, redirect_stdout(stream):
        display.message(report.output_json(result))
    assert json.loads(output.read_text(encoding="ascii")) == result
