"""Tests for CountNodes's input and verification of command-line arguments."""

import os
import sys
from unittest.mock import patch

import pytest

from gator import arguments, report
from gator.checks import check_CountNodes
from gator.exceptions import InvalidCheckArgumentsError

# define the languages and the node types that CountNodes accepts
LANGUAGES = ["Python", "Java", "C", "CPP", "JavaScript"]
NODE_TYPES = ["Comment_Single", "Comment_Multi", "Func_Def"]

# define the start of a list of command-line arguments that has a correct
# file, directory, and count, but no language or node type yet
FILE_DIRECTORY_COUNT = [
    "--file",
    "filename",
    "--directory",
    "directory",
    "--count",
    "5",
]

# define small programs that each contain exactly two of one node type;
# each entry is (language, file name, source code, node type)
PROGRAMS_WITH_TWO_NODES = [
    pytest.param(
        (
            "Python",
            "program.py",
            "def add(a, b):\n    return a + b\n\n\n"
            "def sub(a, b):\n    return a - b\n",
            "Func_Def",
        ),
        id="Python-Func_Def",
    ),
    pytest.param(
        (
            "Java",
            "Program.java",
            "/* one */\nclass Program {\n    /** two */\n    void f() {}\n}\n",
            "Comment_Multi",
        ),
        id="Java-Comment_Multi",
    ),
    pytest.param(
        (
            "C",
            "program.c",
            "// one\n// two\nint main(void) { return 0; }\n",
            "Comment_Single",
        ),
        id="C-Comment_Single",
    ),
    pytest.param(
        (
            "CPP",
            "program.cpp",
            "int add(int a, int b) { return a + b; }\n"
            "int sub(int a, int b) { return a - b; }\n",
            "Func_Def",
        ),
        id="CPP-Func_Def",
    ),
    pytest.param(
        (
            "JavaScript",
            "program.js",
            "// one\nfunction f() {} // two\n",
            "Comment_Single",
        ),
        id="JavaScript-Comment_Single",
    ),
]

# define the checks to run on a program with two nodes;
# each entry is (expected count, exact checking, expected result)
COUNT_SCENARIOS = [
    pytest.param((2, False, True), id="at-least-2-passes"),
    pytest.param((3, False, False), id="at-least-3-fails"),
    pytest.param((2, True, True), id="exactly-2-passes"),
    pytest.param((1, True, False), id="exactly-1-fails"),
]


@pytest.mark.parametrize(
    "commandline_arguments",
    [
        [],
        ["--file"],
        ["--fileWRONG", "filename"],
        ["--file", "filename", "--WRONG"],
        ["--file", "filename", "--directory"],
        ["--file", "filename", "--directory", "directory", "--count"],
        [
            "--file",
            "filename",
            "--directory",
            "directory",
            "--count",
            "five",
        ],
        [*FILE_DIRECTORY_COUNT, "--language"],
        [*FILE_DIRECTORY_COUNT, "--language", "Rust", "--node", "Func_Def"],
        [*FILE_DIRECTORY_COUNT, "--language", "python", "--node", "Func_Def"],
        [*FILE_DIRECTORY_COUNT, "--languageWRONG", "Python"],
        [*FILE_DIRECTORY_COUNT, "--language", "Python", "--node"],
        [*FILE_DIRECTORY_COUNT, "--language", "Python", "--node", "Class"],
        [*FILE_DIRECTORY_COUNT, "--language", "Python", "--node", "func_def"],
        [*FILE_DIRECTORY_COUNT, "--language", "Python", "--nodeWRONG", "X"],
    ],
)
def test_incorrect_commandline_arguments_cannot_parse(
    commandline_arguments, capsys
):
    """Check that incorrect command-line arguments do not parse."""
    with pytest.raises(InvalidCheckArgumentsError) as excinfo:
        _ = check_CountNodes.parse(commandline_arguments)
    captured = capsys.readouterr()
    # there is no standard output or error
    assert captured.err == ""
    assert captured.out == ""
    assert excinfo.value.check_name == "CountNodes"
    assert excinfo.value.usage
    assert excinfo.value.error


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("node", NODE_TYPES)
def test_every_language_and_node_type_can_parse(language, node, not_raises):
    """Check that every supported language and node type parses."""
    with not_raises(InvalidCheckArgumentsError):
        _ = check_CountNodes.parse(
            [*FILE_DIRECTORY_COUNT, "--language", language, "--node", node]
        )


def test_commandline_arguments_can_parse_in_any_order(not_raises):
    """Check that the order of the command-line arguments does not matter."""
    with not_raises(InvalidCheckArgumentsError):
        _ = check_CountNodes.parse(
            [
                "--node",
                "Func_Def",
                "--count",
                "5",
                "--language",
                "Java",
                "--directory",
                "directory",
                "--file",
                "filename",
                "--exact",
            ]
        )


def test_parsed_commandline_arguments_have_correct_values():
    """Check that parsing stores the value of every command-line argument."""
    parsed_arguments = check_CountNodes.parse(
        [
            *FILE_DIRECTORY_COUNT,
            "--language",
            "JavaScript",
            "--node",
            "Comment_Multi",
        ]
    )
    assert parsed_arguments.file == "filename"
    assert parsed_arguments.directory == "directory"
    assert parsed_arguments.count == 5
    assert parsed_arguments.language == "JavaScript"
    assert parsed_arguments.node == "Comment_Multi"
    # exact checking is off unless it is requested
    assert parsed_arguments.exact is False


def test_exact_commandline_argument_turns_on_exact_checking():
    """Check that the --exact command-line argument is stored as True."""
    parsed_arguments = check_CountNodes.parse(
        [
            *FILE_DIRECTORY_COUNT,
            "--language",
            "Python",
            "--node",
            "Func_Def",
            "--exact",
        ]
    )
    assert parsed_arguments.exact is True


@pytest.mark.parametrize("program", PROGRAMS_WITH_TWO_NODES)
@pytest.mark.parametrize("scenario", COUNT_SCENARIOS)
def test_act_produces_output(program, scenario, tmpdir, load_check):
    """Check that running the CountNodes check produces the correct result."""
    language, file_name, source_code, node = program
    expected_count, exact, expected_result = scenario
    testargs = [os.getcwd()]
    with patch.object(sys, "argv", testargs):
        # create a file with two of the chosen node type in a new directory
        new_file = tmpdir.mkdir("containing_directory").join(file_name)
        new_file.write(source_code)
        assert new_file.read() == source_code
        assert len(tmpdir.listdir()) == 1
        overall_directory = (
            tmpdir.dirname + "/" + tmpdir.basename + "/containing_directory"
        )
        commandline_arguments = [
            "CountNodes",
            "--file",
            file_name,
            "--directory",
            overall_directory,
            "--count",
            str(expected_count),
            "--language",
            language,
            "--node",
            node,
        ]
        if exact:
            commandline_arguments.append("--exact")
        parsed_arguments, remaining_arguments = arguments.parse(
            commandline_arguments
        )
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
            # the diagnostic reports the two nodes that were found
            assert "Found 2" in report.get_result()["diagnostic"]
