"""Test cases for invoking the checks that count tree-sitter nodes."""

import pytest

from gator import constants, invoke, report

# define a program for each language with a different number of each node
# type; each entry is (file name, source code, {node type: count})
PROGRAMS = {
    "Python": (
        "program.py",
        '"""Module docstring."""\n'
        "\n\n"
        "def add(first, second):\n"
        "    # add the numbers\n"
        "    return first + second\n"
        "\n\n"
        "def greet(name):\n"
        "    # build the greeting\n"
        '    return "Hello, " + name\n',
        {"Comment_Single": 2, "Comment_Multi": 1, "Func_Def": 2},
    ),
    "Java": (
        "Program.java",
        "/** Javadoc for the class. */\n"
        "public class Program {\n"
        "    // a line comment\n"
        "    public int add(int first, int second) {\n"
        "        return first + second;\n"
        "    }\n"
        "\n"
        "    /* a block comment */\n"
        "    public String greet(String name) {\n"
        '        return "Hello, " + name; // trailing comment\n'
        "    }\n"
        "}\n",
        {"Comment_Single": 2, "Comment_Multi": 2, "Func_Def": 2},
    ),
    "C": (
        "program.c",
        "/* block comment */\n"
        "// line one\n"
        "int add(int first, int second) { return first + second; }\n"
        "// line two\n"
        "int sub(int first, int second) { return first - second; }\n"
        "int mul(int first, int second) { return first * second; }\n",
        {"Comment_Single": 2, "Comment_Multi": 1, "Func_Def": 3},
    ),
    "CPP": (
        "program.cpp",
        "// line one\n"
        "/* block one */\n"
        "/* block two */\n"
        "/* block three */\n"
        "int add(int a, int b) { return a + b; }\n",
        {"Comment_Single": 1, "Comment_Multi": 3, "Func_Def": 1},
    ),
    "JavaScript": (
        "program.js",
        "// line one\n"
        "// line two\n"
        "// line three\n"
        "function add(a, b) { return a + b; } /* block comment */\n"
        "function sub(a, b) { return a - b; }\n",
        {"Comment_Single": 3, "Comment_Multi": 1, "Func_Def": 2},
    ),
}

# define one test case for each language and node type
CASES = [
    pytest.param(language, node, count, id=f"{language}-{node}")
    for language, (_, _, counts) in PROGRAMS.items()
    for node, count in counts.items()
]


def write_program(tmpdir, language):
    """Write the program for a language into a new directory and return it."""
    file_name, source_code, _ = PROGRAMS[language]
    program_file = tmpdir.mkdir("subdirectory").join(file_name)
    program_file.write(source_code)
    assert program_file.read() == source_code
    return tmpdir.dirname + "/" + tmpdir.basename + "/" + "subdirectory"


# pylint: disable=unused-argument
@pytest.mark.parametrize("language,node,count", CASES)
def test_node_check_passes_with_enough_nodes(
    language, node, count, tmpdir, reset_results_dictionary
):
    """Check that the node check passes when there are at least enough nodes."""
    directory = write_program(tmpdir, language)
    file_name = PROGRAMS[language][0]
    result = invoke.invoke_all_node_checks(
        file_name, directory, count, language, node
    )
    details = report.get_result()
    assert result is True
    assert details[constants.results.Outcome] is True
    assert details[constants.results.Diagnostic] == ""
    # the description names the file, the count, the node, and the language
    description = details[constants.results.Description]
    assert file_name in description
    assert f"at least {count}" in description
    assert node in description
    assert language in description


# pylint: disable=unused-argument
@pytest.mark.parametrize("language,node,count", CASES)
def test_node_check_fails_without_enough_nodes(
    language, node, count, tmpdir, reset_results_dictionary
):
    """Check that the node check fails when there are not enough nodes."""
    directory = write_program(tmpdir, language)
    file_name = PROGRAMS[language][0]
    result = invoke.invoke_all_node_checks(
        file_name, directory, count + 1, language, node
    )
    details = report.get_result()
    assert result is False
    assert details[constants.results.Outcome] is False
    # the diagnostic reports how many nodes were found and in which file
    diagnostic = details[constants.results.Diagnostic]
    assert f"Found {count}" in diagnostic
    assert file_name in diagnostic


# pylint: disable=unused-argument
@pytest.mark.parametrize("language,node,count", CASES)
def test_node_check_passes_with_exact_count(
    language, node, count, tmpdir, reset_results_dictionary
):
    """Check that the exact node check passes for exactly the right count."""
    directory = write_program(tmpdir, language)
    file_name = PROGRAMS[language][0]
    result = invoke.invoke_all_node_checks(
        file_name, directory, count, language, node, True
    )
    details = report.get_result()
    assert result is True
    assert details[constants.results.Outcome] is True
    assert details[constants.results.Diagnostic] == ""
    assert f"exactly {count}" in details[constants.results.Description]


# pylint: disable=unused-argument
@pytest.mark.parametrize("language,node,count", CASES)
def test_node_check_fails_with_wrong_exact_count(
    language, node, count, tmpdir, reset_results_dictionary
):
    """Check that the exact node check fails when there are too many nodes."""
    directory = write_program(tmpdir, language)
    file_name = PROGRAMS[language][0]
    result = invoke.invoke_all_node_checks(
        file_name, directory, count - 1, language, node, True
    )
    details = report.get_result()
    assert result is False
    assert details[constants.results.Outcome] is False
    assert f"Found {count}" in details[constants.results.Diagnostic]


# pylint: disable=unused-argument
def test_node_check_with_wildcard_uses_file_with_fewest_nodes(
    tmpdir, reset_results_dictionary
):
    """Check that a wildcard checks every file and reports the fewest nodes."""
    subdirectory = tmpdir.mkdir("subdirectory")
    subdirectory.join("more.py").write(
        "def one():\n    return 1\n\n\ndef two():\n    return 2\n"
    )
    subdirectory.join("fewer.py").write("def one():\n    return 1\n")
    directory = tmpdir.dirname + "/" + tmpdir.basename + "/" + "subdirectory"
    # every file has at least one function definition
    result = invoke.invoke_all_node_checks(
        "*.py", directory, 1, "Python", "Func_Def"
    )
    assert result is True
    report.reset()
    # fewer.py does not have two function definitions
    result = invoke.invoke_all_node_checks(
        "*.py", directory, 2, "Python", "Func_Def"
    )
    details = report.get_result()
    assert result is False
    assert "Found 1" in details[constants.results.Diagnostic]
    assert "fewer.py" in details[constants.results.Diagnostic]


# pylint: disable=unused-argument
def test_exact_node_check_with_wildcard_fails_if_any_file_differs(
    tmpdir, reset_results_dictionary
):
    """Check that an exact wildcard check fails if one file has more nodes."""
    subdirectory = tmpdir.mkdir("subdirectory")
    subdirectory.join("more.py").write(
        "def one():\n    return 1\n\n\ndef two():\n    return 2\n"
    )
    subdirectory.join("fewer.py").write("def one():\n    return 1\n")
    directory = tmpdir.dirname + "/" + tmpdir.basename + "/" + "subdirectory"
    # the file with the fewest nodes has exactly one, but more.py has two
    result = invoke.invoke_all_node_checks(
        "*.py", directory, 1, "Python", "Func_Def", True
    )
    details = report.get_result()
    assert result is False
    assert details[constants.results.Outcome] is False
    assert "Found 2" in details[constants.results.Diagnostic]
    assert "more.py" in details[constants.results.Diagnostic]


# pylint: disable=unused-argument
def test_node_check_fails_for_missing_file(tmpdir, reset_results_dictionary):
    """Check that the node check fails when the file does not exist."""
    tmpdir.mkdir("subdirectory")
    directory = tmpdir.dirname + "/" + tmpdir.basename + "/" + "subdirectory"
    result = invoke.invoke_all_node_checks(
        "missing.py", directory, 1, "Python", "Func_Def"
    )
    details = report.get_result()
    assert result is False
    assert details[constants.results.Outcome] is False
    assert "Found 0" in details[constants.results.Diagnostic]


# pylint: disable=unused-argument
@pytest.mark.parametrize(
    "node", ["Comment_Single", "Comment_Multi", "Func_Def"]
)
def test_node_check_fails_for_unsupported_language(
    node, tmpdir, reset_results_dictionary
):
    """Check that the node check fails for a language it does not support."""
    tmpdir.mkdir("subdirectory").join("program.rs").write(
        "// comment\n/* comment */\nfn main() {}\n"
    )
    directory = tmpdir.dirname + "/" + tmpdir.basename + "/" + "subdirectory"
    result = invoke.invoke_all_node_checks(
        "program.rs", directory, 1, "Rust", node
    )
    details = report.get_result()
    assert not result
    assert not details[constants.results.Outcome]
    assert details[constants.results.Diagnostic] != ""
    assert "Rust" in details[constants.results.Description]


# pylint: disable=unused-argument
def test_node_check_fails_for_unsupported_node_type(
    tmpdir, reset_results_dictionary
):
    """Check that the node check fails for a node type it does not support."""
    directory = write_program(tmpdir, "Python")
    result = invoke.invoke_all_node_checks(
        "program.py", directory, 1, "Python", "Class_Def"
    )
    details = report.get_result()
    assert not result
    assert not details[constants.results.Outcome]
    assert details[constants.results.Diagnostic] != ""
    assert "Class_Def" in details[constants.results.Description]
