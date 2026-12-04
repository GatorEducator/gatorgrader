"""Test cases for the nodes module that counts tree-sitter nodes."""

import pytest

from gator import nodes

# define the languages and the node types that nodes.py supports
LANGUAGES = ["Python", "Java", "C", "CPP", "JavaScript"]
NODE_TYPES = ["Comment_Single", "Comment_Multi", "Func_Def"]

# define a small sample program for each language; each sample also
# contains a string with comment markers inside of it that must not count
PYTHON_SOURCE = "\n".join(
    [
        '"""Module docstring."""',
        "",
        'URL = "https://example.com/#not-a-comment"',
        "",
        "",
        "def add(first, second):",
        '    """Add two numbers."""',
        "    # add the numbers",
        "    return first + second",
        "",
        "",
        "def greet(name):",
        "    # build the greeting",
        '    return "Hello, " + name  # trailing comment',
        "",
    ]
)

JAVA_SOURCE = """/* Block comment at the top */
public class Greeter {
    // a line comment
    private String url = "http://example.com // not a comment";

    /** Javadoc for greet. */
    public String greet(String name) {
        // another line comment
        return "Hello, " + name;
    }

    public int add(int first, int second) {
        return first + second; // trailing comment
    }
}
"""

C_SOURCE = """/* Block comment at the top */
#include <stdio.h>

// a line comment
int add(int first, int second) {
    return first + second; // trailing comment
}

/* another block comment */
void greet(const char *name) {
    const char *url = "http://example.com /* not a comment */";
    printf("Hello, %s", name);
}
"""

CPP_SOURCE = """/* Block comment at the top */
#include <iostream>
#include <string>

// a line comment
int add(int first, int second) {
    return first + second; // trailing comment
}

/* another block comment */
std::string greet(const std::string &name) {
    std::string url = "http://example.com // not a comment";
    return "Hello, " + name;
}
"""

JAVASCRIPT_SOURCE = """/* Block comment at the top */
// a line comment
function add(first, second) {
  return first + second; // trailing comment
}

const url = "http://example.com // not a comment";

function greet(name) {
  /* another block comment */
  return `Hello, ${name} /* not a comment */`;
}
"""

SAMPLES = {
    "Python": PYTHON_SOURCE,
    "Java": JAVA_SOURCE,
    "C": C_SOURCE,
    "CPP": CPP_SOURCE,
    "JavaScript": JAVASCRIPT_SOURCE,
}

# define the expected number of each node type in each sample program
# --> Comment_Single: single-line comments
# --> Comment_Multi: multiple-line comments (docstrings in Python)
# --> Func_Def: function definitions
EXPECTED_COUNTS = [
    ("Python", "Comment_Single", 3),
    ("Python", "Comment_Multi", 2),
    ("Python", "Func_Def", 2),
    ("Java", "Comment_Single", 3),
    ("Java", "Comment_Multi", 2),
    ("Java", "Func_Def", 2),
    ("C", "Comment_Single", 2),
    ("C", "Comment_Multi", 2),
    ("C", "Func_Def", 2),
    ("CPP", "Comment_Single", 2),
    ("CPP", "Comment_Multi", 2),
    ("CPP", "Func_Def", 2),
    ("JavaScript", "Comment_Single", 2),
    ("JavaScript", "Comment_Multi", 2),
    ("JavaScript", "Func_Def", 2),
]

# define text that needs more bytes than characters in UTF-8 (an accented
# letter and a check mark); tree-sitter reports positions in bytes, so code
# that uses those positions to slice a Python string reads the wrong text
NON_ASCII_TEXT = "caf\u00e9 \u2713"

# mark the tests that fail because of a known bug in nodes.py: it slices the
# source code with tree-sitter byte offsets instead of using node.text
KNOWN_BUG_BYTE_OFFSETS = pytest.mark.xfail(
    reason="known bug: nodes.py slices text with byte offsets; "
    "use node.text.decode('utf-8') instead",
    raises=AssertionError,
    strict=False,
)


def count_nodes(code, language, node):
    """Count the nodes of one type in source code written in a language."""
    # every test calls nodes.py through this function, so if the name or
    # the parameters of parse_tree_sitter change, only this line changes
    return nodes.parse_tree_sitter(code, language, node)


@pytest.mark.parametrize("language,node,expected_count", EXPECTED_COUNTS)
def test_count_nodes_in_sample_programs(language, node, expected_count):
    """Check that each node type is counted correctly in each language."""
    assert count_nodes(SAMPLES[language], language, node) == expected_count


@pytest.mark.parametrize("language,node,expected_count", EXPECTED_COUNTS)
def test_count_nodes_with_windows_line_endings(language, node, expected_count):
    """Check that Windows line endings do not change any node count."""
    windows_source = SAMPLES[language].replace("\n", "\r\n")
    assert count_nodes(windows_source, language, node) == expected_count


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("node", NODE_TYPES)
def test_count_nodes_in_empty_source(language, node):
    """Check that empty source code does not contain any node type."""
    assert count_nodes("", language, node) == 0


@pytest.mark.parametrize(
    "language,code",
    [
        (
            "Python",
            'url = "https://example.com/#top"\nhint = "# not a comment"\n',
        ),
        ("Java", 'class A { String s = "// no /* no */"; }\n'),
        ("C", 'const char *s = "// no /* no */";\n'),
        ("CPP", 'std::string s = "// no /* no */";\n'),
        (
            "JavaScript",
            'const s = "// no /* no */";\n'
            "const t = `// no`;\n"
            "const r = /\\/\\/no/;\n",
        ),
    ],
)
@pytest.mark.parametrize("node", ["Comment_Single", "Comment_Multi"])
def test_comment_markers_inside_strings_are_not_counted(language, code, node):
    """Check that comment markers inside strings are not counted."""
    assert count_nodes(code, language, node) == 0


@pytest.mark.parametrize(
    "language,code,node,expected_count",
    [
        pytest.param(
            "Python",
            f'name = "{NON_ASCII_TEXT}"\n\n\ndef greet():\n'
            '    """Greet."""\n    # comment\n    return name\n',
            "Comment_Single",
            1,
            id="Python-Comment_Single",
        ),
        pytest.param(
            "Python",
            f'name = "{NON_ASCII_TEXT}"\n\n\ndef greet():\n'
            '    """Greet."""\n    # comment\n    return name\n',
            "Comment_Multi",
            1,
            marks=KNOWN_BUG_BYTE_OFFSETS,
            id="Python-Comment_Multi",
        ),
        pytest.param(
            "Python",
            f'name = "{NON_ASCII_TEXT}"\n\n\ndef greet():\n'
            '    """Greet."""\n    # comment\n    return name\n',
            "Func_Def",
            1,
            id="Python-Func_Def",
        ),
        pytest.param(
            "Java",
            f'class A {{\n    String s = "{NON_ASCII_TEXT}";\n'
            "    // line\n    /* block */\n    void f() {}\n}\n",
            "Comment_Single",
            1,
            id="Java-Comment_Single",
        ),
        pytest.param(
            "Java",
            f'class A {{\n    String s = "{NON_ASCII_TEXT}";\n'
            "    // line\n    /* block */\n    void f() {}\n}\n",
            "Comment_Multi",
            1,
            id="Java-Comment_Multi",
        ),
        pytest.param(
            "Java",
            f'class A {{\n    String s = "{NON_ASCII_TEXT}";\n'
            "    // line\n    /* block */\n    void f() {}\n}\n",
            "Func_Def",
            1,
            id="Java-Func_Def",
        ),
        pytest.param(
            "C",
            f'const char *s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nint f(void) { return 0; }\n",
            "Comment_Single",
            1,
            marks=KNOWN_BUG_BYTE_OFFSETS,
            id="C-Comment_Single",
        ),
        pytest.param(
            "C",
            f'const char *s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nint f(void) { return 0; }\n",
            "Comment_Multi",
            1,
            marks=KNOWN_BUG_BYTE_OFFSETS,
            id="C-Comment_Multi",
        ),
        pytest.param(
            "C",
            f'const char *s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nint f(void) { return 0; }\n",
            "Func_Def",
            1,
            id="C-Func_Def",
        ),
        pytest.param(
            "CPP",
            f'const char *s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nint f() { return 0; }\n",
            "Comment_Single",
            1,
            marks=KNOWN_BUG_BYTE_OFFSETS,
            id="CPP-Comment_Single",
        ),
        pytest.param(
            "CPP",
            f'const char *s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nint f() { return 0; }\n",
            "Comment_Multi",
            1,
            marks=KNOWN_BUG_BYTE_OFFSETS,
            id="CPP-Comment_Multi",
        ),
        pytest.param(
            "CPP",
            f'const char *s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nint f() { return 0; }\n",
            "Func_Def",
            1,
            id="CPP-Func_Def",
        ),
        pytest.param(
            "JavaScript",
            f'const s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nfunction f() {}\n",
            "Comment_Single",
            1,
            marks=KNOWN_BUG_BYTE_OFFSETS,
            id="JavaScript-Comment_Single",
        ),
        pytest.param(
            "JavaScript",
            f'const s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nfunction f() {}\n",
            "Comment_Multi",
            1,
            marks=KNOWN_BUG_BYTE_OFFSETS,
            id="JavaScript-Comment_Multi",
        ),
        pytest.param(
            "JavaScript",
            f'const s = "{NON_ASCII_TEXT}";\n'
            "// line\n/* block */\nfunction f() {}\n",
            "Func_Def",
            1,
            id="JavaScript-Func_Def",
        ),
    ],
)
def test_count_nodes_after_non_ascii_text(
    language, code, node, expected_count
):
    """Check that non-ASCII text before a node does not change the count."""
    assert count_nodes(code, language, node) == expected_count


@pytest.mark.xfail(
    reason="known bug: ''' docstrings are fixed on the add-test-cases "
    "branch (commit 518ce04) but that fix is not on this branch yet",
    raises=AssertionError,
    strict=False,
)
def test_python_single_quote_docstrings_are_multiline_comments():
    """Check that docstrings with single quotes count as multiline comments."""
    code = "def greet():\n    '''Greet the user.'''\n    return 1\n"
    assert count_nodes(code, "Python", "Comment_Multi") == 1


def test_python_methods_and_nested_functions_are_function_definitions():
    """Check that Python methods and nested functions are all counted."""
    code = "\n".join(
        [
            "class Greeter:",
            "    def greet(self):",
            "        def shout():",
            "            return 1",
            "        return shout()",
            "",
            "    def leave(self):",
            "        return 2",
            "",
        ]
    )
    assert count_nodes(code, "Python", "Func_Def") == 3


def test_unsupported_node_type_is_not_counted():
    """Check that a node type that nodes.py does not support is not counted."""
    assert not count_nodes(PYTHON_SOURCE, "Python", "Class_Def")


def test_function_definitions_in_unsupported_language_are_not_counted():
    """Check that an unsupported language has no counted function definitions."""
    assert count_nodes("fn main() {}", "Rust", "Func_Def") == 0
