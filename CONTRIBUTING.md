# How to Contribute

Thank you for taking time to contribute to GatorGrader! This guide will help you
to effectively contribute to the project.

## Table of Contents

* [Code of Conduct](#code-of-conduct)
* [Raising an Issue](#raising-an-issue)
* [Making a Pull Request](#making-a-pull-request)
* [Project Standards](#project-standards)
  + [Development Environment](#development-environment)
  + [Automated Testing](#automated-testing)
  + [Test Coverage](#test-coverage)
  + [Code Linting](#code-linting)
  + [Continuous Integration](#continuous-integration)
  + [Program Debugging](#program-debugging)
* [External Resources](#external-resources)

## Code of Conduct

We ask that everyone contributing to this project follow the [code of
conduct](CODE_OF_CONDUCT.md). Please report any violations to
[@gkapfham](https://github.com/gkapfham).

## Raising an Issue

First, check the [Issue
Tracker](https://github.com/GatorEducator/gatorgrader/issues) to make sure that
someone has not already raised your issue. If you have a new issue to raise, go
ahead and [raise
it](https://github.com/GatorEducator/gatorgrader/issues/new/choose)! At this
point you should decide if your issue is a "Bug report" or a "Feature request"
and then click the green "Get started" button. Please follow the provided
template when you are describing your issue.

## Making a Pull Request

The development team uses the [GitHub Flow
Model](https://guides.github.com/introduction/flow/) to guide our engineering of
this tool and we invite you to also follow it as you make a contribution. If you
have a new feature or bug fix that you want the project maintainers to merge
into GatorGrader, then you should make a [pull
request](https://github.com/GatorEducator/gatorgrader/pulls). Please follow the
provided template when you are describing your pull request, bearing in mind
that the project maintainers will not merge any pull requests that either do not
adhere to the template or break any aspects of the automated build. You should
read the following subsection to learn more about the project standards to which
all of GatorGrader's contributors adhere.

## Project Standards

### Development Environment

GatorGrader requires Python 3.13 or later. Install [Git](https://git-scm.com/)
and [uv](https://docs.astral.sh/uv/) to manage the repository, Python, and
development dependencies. Clone the repository with:

```bash
git clone https://github.com/GatorEducator/gatorgrader.git
```

If you are not already a member of GatorGrader's development team, then we
suggest that you fork its GitHub repository and use it for the work that you
intend to contribute. If you plan to develop new features for GatorGrader then
you will want to run the tool's test suite in
[Pytest](https://github.com/pytest-dev/pytest). Therefore, you will need to
install the developer dependencies by running `uv sync` in the directory that
contains GatorGrader.

### Automated Testing

The developers use [Pytest](https://docs.pytest.org/en/latest/) for testing
GatorGrader. There are several different ways in which you can run the provided
test suite. If you want to run the test suite to see if the test cases are
passing, then you can type this command in a terminal window.

```bash
uv run task test
```

### Test Coverage

Along with running the test suite, the developers of GatorGrader use statement
and branch coverage to inform their testing activities. Please make sure that
you maintain 100% statement and branch coverage as you add new features or
introduce bug fixes. If it is not possible for you to maintain complete
statement and branch coverage, please document the circumstances in your pull
request. To see the coverage of the tests while also highlighting the lines that
are not currently covered by the tests, you can type this command in a terminal
window.

```bash
uv run task cover
```

### Code Linting

The developers of GatorGrader use Ruff and other tools for linting and code
formatting. Please make sure that the source code
in your pull request fully adheres to the project's coding standard as enforced
by all of the automated linting tools. If it is not possible for you to maintain
compliance with the checks made by these tools, then please document the
circumstances in your pull request. If you have installed GatorGrader's
development dependencies with uv, you can run all of the linters by typing
this command in a terminal window.

```bash
uv run task lint
```

### Continuous Integration

GitHub Actions runs lint and coverage checks on Ubuntu with Python 3.13,
3.14, and 3.15. The test matrix runs these Python versions on Linux, macOS,
and Windows.

### Program Debugging

The developers of GatorGrader use [Snoop](https://github.com/alexmojaki/snoop)
to support interactive debugging in circumstances when, say, a test case fails
or the program crashes during manual testing. You can enable Snoop-based
debugging for a specific Python module by adding the following code to the top
of the file, substituting `rrt` for a [color
scheme](https://help.farbox.com/pygments.html) that you enjoy using.

```python
import snoop
snoop.install(color="rrt")
```

For any Python function for which you want to enable Snoop-based debugging, you
can add the `@snoop` annotation immediately before the declaration of the
function. More details about the use of Snoop for debugging are available on
Snoop's GitHub repository.

## External Resources

GatorGrader's creators give presentations about the development, use, and
assessment of the tool. To better understand the goals of GatorGrader, you can
review the following list of presentations given by our team.

- [A Hands-on Guide to Teaching Programming with GitHub, Travis CI, and Python](https://speakerdeck.com/gkapfham/a-hands-on-guide-to-teaching-programming-with-github-travis-ci-and-python) <br> *at PyOhio 2018*
- [Using GitHub, Travis CI, and Python to Introduce Collaborative Software Development](https://speakerdeck.com/gkapfham/using-github-travis-ci-and-python-to-introduce-collaborative-software-development) <br> *at PyCon Education Summit 2018*
- [Using Python, Travis CI, and GitHub to Effectively Teach Programming](https://speakerdeck.com/gkapfham/using-python-travis-ci-and-github-to-effectively-teach-programming) <br> *at PyGotham 2018*
