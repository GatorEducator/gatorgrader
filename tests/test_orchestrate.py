"""Test cases for the orchestrate module."""

import pytest

from gator import orchestrate


@pytest.mark.parametrize(
    ("check", "options"),
    [
        ("CountFileLines", []),
        ("CountFileParagraphs", []),
        ("CountFileWords", []),
        ("CountParagraphWords", []),
        ("CountSingleLineComments", ["--language", "Python"]),
        ("CountMultipleLineComments", ["--language", "Python"]),
        ("CountMarkdownTags", ["--tag", "heading"]),
        ("MatchFileFragment", ["--fragment", "TODO"]),
        ("MatchFileRegex", ["--regex", "TODO"]),
    ],
)
@pytest.mark.parametrize(
    "target",
    [
        pytest.param(("missing.md", ".", False), id="missing-file"),
        pytest.param(("empty.md", "missing", False), id="missing-directory"),
        pytest.param(("*.txt", ".", False), id="unmatched-glob"),
        pytest.param(("subfolder", ".", False), id="directory-entry"),
        pytest.param(("empty.md", ".", True), id="empty-file"),
    ],
)
def test_file_count_requires_matching_file(check, options, target, tmp_path):
    """Distinguish missing inputs from existing files with zero matches."""
    file_pattern, directory_name, expected = target
    (tmp_path / "empty.md").touch()
    (tmp_path / "subfolder").mkdir()
    directory = str(tmp_path / directory_name)
    _, passed, diagnostic = orchestrate.main_api(
        [
            check,
            "--file",
            file_pattern,
            "--directory",
            directory,
            "--count",
            "0",
            "--exact",
            *options,
        ]
    )
    assert passed is expected
    if not expected:
        assert (
            diagnostic
            == f"Did not find {file_pattern} in the {directory} directory"
        )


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
