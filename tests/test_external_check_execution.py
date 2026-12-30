"""Keep failures from real external checkers in the normal result pipeline."""

import pytest

from gator import checkers, constants, orchestrate, report
from gator.exceptions import InvalidCheckArgumentsError


@pytest.fixture
def external_checks(tmp_path):
    """Create ordinary plugin modules and isolate the plugin loader state."""
    actions = {
        "silent": "return True",
        "boom": 'raise RuntimeError("external check failed")',
        "partial": (
            'invoke.report_result(True, "premature success", "")\n'
            '    raise ValueError("later failure")'
        ),
        "pass": 'invoke.report_result(True, "external success", "")\n    return True',
        "fail": 'invoke.report_result(False, "external failure", "detail")\n    return False',
        "interrupt": "raise KeyboardInterrupt()",
        "exit": "raise SystemExit(7)",
    }
    for name, action in actions.items():
        (tmp_path / f"check_{name}.py").write_text(
            "import argparse\n"
            "from gator import checkers, invoke\n"
            "def get_parser():\n"
            "    parser = argparse.ArgumentParser()\n"
            "    parser.add_argument('--required')\n"
            "    return parser\n"
            "def parse(args):\n"
            "    return checkers.parse(get_parser, args)\n"
            "def act(main_parsed_arguments, check_remaining_arguments):\n"
            "    parse(check_remaining_arguments)\n"
            f"    {action}\n",
            encoding="utf-8",
        )
    checkers.reset_source()
    report.reset()
    try:
        yield ["--checkerdir", str(tmp_path), "--nowelcome"]
    finally:
        checkers.reset_source()
        report.reset()


@pytest.mark.parametrize("name", ["silent", "boom", "partial"])
@pytest.mark.parametrize("description", [None, "custom description"])
@pytest.mark.parametrize("api", ["main_cli", "main_api"])
def test_external_failure_is_reported(external_checks, name, description, api):
    """Fail cleanly even if a plugin leaves a previous or premature result."""
    report.set_result("earlier success", True, "")
    args = [*external_checks, name]
    if description:
        args = ["--description", description, *args]
    result = getattr(orchestrate, api)(args)
    if api == "main_cli":
        assert result == 1
    else:
        assert result[1] is False
    current = report.get_result()
    assert current[constants.results.Outcome] is False
    assert current[constants.results.Description] != "earlier success"
    assert current[constants.results.Description] != "premature success"
    if description:
        assert current[constants.results.Description] == description
    if name == "silent":
        assert "report" in current[constants.results.Diagnostic]
    else:
        assert "failure" in current[constants.results.Diagnostic] or (
            "failed" in current[constants.results.Diagnostic]
        )


@pytest.mark.parametrize("name,passed", [("pass", True), ("fail", False)])
def test_external_valid_result_is_unchanged(external_checks, name, passed):
    """Preserve both successful and deliberately failing external checks."""
    result = orchestrate.main_api([*external_checks, name])
    assert result[1] is passed
    assert result[0] == ("external success" if passed else "external failure")


def test_external_invalid_arguments_still_raise(external_checks):
    """Keep the existing argument error contract for an external checker."""
    with pytest.raises(InvalidCheckArgumentsError):
        orchestrate.main_api([*external_checks, "pass", "--unknown"])


@pytest.mark.parametrize(
    "name,error", [("interrupt", KeyboardInterrupt), ("exit", SystemExit)]
)
def test_external_control_flow_still_raises(external_checks, name, error):
    """Let intentional process exit and user interruption propagate."""
    with pytest.raises(error):
        orchestrate.main_api([*external_checks, name])
