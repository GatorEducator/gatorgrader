"""Display output for GatorGrader's command-line interface."""

from rich.console import Console
from rich.text import Text

from gator import constants
from gator.exceptions import (
    InvalidCheckArgumentsError,
    InvalidCheckError,
    InvalidSystemArgumentsError,
)

console = Console()


def _fallback_status(text, encoding):
    """Replace report prefixes only and escape unencodable user text."""
    marker, space, body = text.partition(" ")
    if marker == constants.markers.Checkmark:
        marker = "OK"
    elif marker == constants.markers.Xmark:
        marker = "FAIL"
        indent = f"\n{constants.markers.Tab}"
        description, arrow, diagnostic = body.rpartition(
            f"{indent}{constants.markers.Arrow} "
        )
        if arrow:
            body = f"{description}{indent}-> {diagnostic}"
    text = marker + space + body
    return Text(text.encode(encoding, "backslashreplace").decode(encoding))


def _print_status(text):
    """Keep ASCII reports and encoding fallbacks literal during Rich rendering."""
    if isinstance(text, str) and text.isascii():
        # Emoji aliases in JSON must not introduce unencodable characters.
        text = Text(text)
    elif isinstance(text, str):
        encoding = getattr(console.file, "encoding", None) or "ascii"
        try:
            text.encode(encoding)
        except UnicodeEncodeError:
            text = _fallback_status(text, encoding)
        except LookupError:
            text = _fallback_status(text, "ascii")
    console.print(text)


def welcome_message():
    """Display a welcome message."""
    console.print()
    _print_status(
        f"{constants.markers.Checkmark} GatorGrader: "
        "Automatically Check the Files of Programmers and Writers"
    )
    console.print("https://github.com/GatorEducator/gatorgrader")
    console.print()


def incorrect_system_arguments_message(
    error: InvalidSystemArgumentsError = None,
):
    """Display a message for incorrect arguments."""
    console.print("Incorrect command-line arguments.")
    if error and isinstance(error, InvalidCheckError):
        console.print(error.check_name + " is not a valid check.")
    console.print()


def incorrect_check_arguments_message(
    error: InvalidCheckArgumentsError = None,
):
    """Display a message for invalid check arguments."""
    console.print("Incorrect check arguments.")
    console.print()
    if error:
        console.print(error.error)
        console.print(error.usage)
        console.print()


def help_reminder():
    """Display a message to remind for the use of help."""
    console.print(
        "Use gatorgrader --help to show details about GatorGrader's use."
    )
    console.print()


def message(requested_message):
    """Display any requested message and then a newline."""
    _print_status(requested_message)
    console.print()


def line(message=""):
    """Display a newline."""
    console.print(message)
