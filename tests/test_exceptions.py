"""Test cases for the exceptions module."""

from gator.exceptions import InvalidCheckArgumentsError


def test_invalid_check_arguments_without_error_message():
    """Ensure a message-less InvalidCheckArgumentsError can be constructed."""
    error = InvalidCheckArgumentsError(
        [], "usage: TestCheck", None, "TestCheck"
    )
    assert error.arguments == []
    assert error.usage == "usage: TestCheck"
    assert error.error == ""
    assert error.check_name == "TestCheck"
