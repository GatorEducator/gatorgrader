"""Check the minimum Python version in the README and CI."""

import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _minimum_python_version(requirement: str) -> str:
    """Extract the inclusive minimum from the package requirement."""
    specifiers = requirement.replace(" ", "").split(",")
    minimums = [
        specifier.removeprefix(">=")
        for specifier in specifiers
        if specifier.startswith(">=")
    ]
    assert len(minimums) == 1, f"Expected one lower bound in {requirement!r}"
    return minimums[0]


def test_readme_matches_minimum_python_version() -> None:
    """Keep the README requirement in sync with package metadata."""
    project = tomllib.loads(
        (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )["project"]
    requirement = project["requires-python"]
    minimum = _minimum_python_version(requirement)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    prefix = f"{project['name']} requires Python ".casefold()
    declarations = " ".join(readme.casefold().split()).split(prefix)[1:]
    expected = f"{minimum} or later."
    assert len(declarations) == 1 and declarations[0].startswith(expected), (
        f"README.md must declare Python {minimum} or later once "
        f"to match pyproject.toml ({requirement!r})"
    )


def test_ci_matrix_matches_minimum_python_version() -> None:
    """Require the test matrix to start at the package minimum."""
    project = tomllib.loads(
        (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )["project"]
    minimum = _minimum_python_version(project["requires-python"])
    workflow_path = ROOT / ".github" / "workflows" / "main.yml"
    workflow = yaml.safe_load(workflow_path.read_text(encoding="utf-8"))
    versions = workflow["jobs"]["test"]["strategy"]["matrix"]["python-version"]
    assert versions, "main.yml test matrix must list Python versions"
    ci_minimum = min(
        versions, key=lambda version: tuple(map(int, version.split(".")))
    )
    assert ci_minimum == minimum, (
        f"main.yml test matrix starts at Python {ci_minimum}, "
        f"but pyproject.toml requires Python {minimum} or later"
    )
