"""Check the documented minimum Python version."""

import tomllib
from pathlib import Path


def test_readme_matches_minimum_python_version() -> None:
    """Keep the README requirement in sync with package metadata."""
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads(
        (root / "pyproject.toml").read_text(encoding="utf-8")
    )["project"]
    requirement = project["requires-python"]
    specifiers = requirement.replace(" ", "").split(",")
    minimums = [
        specifier.removeprefix(">=")
        for specifier in specifiers
        if specifier.startswith(">=")
    ]
    assert len(minimums) == 1, f"Expected one lower bound in {requirement!r}"
    minimum = minimums[0]
    readme = (root / "README.md").read_text(encoding="utf-8")
    prefix = f"{project['name']} requires Python ".casefold()
    declarations = " ".join(readme.casefold().split()).split(prefix)[1:]
    expected = f"{minimum} or later."
    assert len(declarations) == 1 and declarations[0].startswith(expected), (
        f"README.md must declare Python {minimum} or later once "
        f"to match pyproject.toml ({requirement!r})"
    )
