"""Check that a file in a directory contains a specified number of a given node type."""

import argparse

from gator import checkers, constants, invoke


def get_parser():
    """Get a parser for the arguments provided on the command-line."""
    # create the parser with the default help formatter
    # use a new description since this is a stand-alone check
    parser = argparse.ArgumentParser(
        prog="CountNodes",
        description="Check Provided by GatorGrader: CountNodes",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    # Required Named Checker Arguments {{{

    required_group = parser.add_argument_group("required checker arguments")

    # FILE: the file
    # REQUIRED? Yes
    required_group.add_argument(
        "--file", type=str, help="file for checking", required=True
    )

    # DIRECTORY: the directory containing the file
    # REQUIRED? Yes
    required_group.add_argument(
        "--directory",
        type=str,
        metavar="DIR",
        help="directory with file for checking",
        required=True,
    )

    # COUNT: the number of nodes by type
    # REQUIRED? Yes
    required_group.add_argument(
        "--count",
        type=int,
        help="how many of a given node type should exist",
        required=True,
    )

    # LANGUAGE: what language the check is in
    # REQUIRED? Yes
    required_group.add_argument(
        "--language",
        type=str,
        metavar="LANG",
        choices=[
            constants.languages.Java,
            constants.languages.Python,
            constants.languages.CPP,
            constants.languages.C,
            constants.languages.JavaScript,
        ],
        help="language for the multiple-line comments",
    )

    # NODE: what node type the check is for
    # REQUIRED? Yes
    required_group.add_argument(
        "--node",
        type=str,
        metavar="NODE",
        choices=[
            constants.node_types.Comment_Single,
            constants.node_types.Comment_Multi,
            constants.node_types.Func_Def,
        ],
        help="language for the multiple-line comments",
    )

    # }}}

    # Optional Named Checker Arguments {{{

    optional_group = parser.add_argument_group("optional check arguments")

    # EXACT: perform exact checking for commit counts (i.e,. "==" instead of ">=")
    # REQUIRED? No
    optional_group.add_argument(
        "--exact",
        help="equals instead of a minimum number",
        default=False,
        action="store_true",
    )

    # }}}
    return parser


def parse(args):
    """Use the parser on the provided arguments."""
    return checkers.parse(get_parser, args)


# pylint: disable=unused-argument
def act(main_parsed_arguments, check_remaining_arguments):
    """Perform the action for this check."""
    # extract the two arguments for this check:
    # --> file is the name of the file for which the search is conducted
    # --> directory is the name of the directory that should contain the specified file
    # --> count is required to specify the expected number of multiple-line comments in the file
    # --> language is the programming language for the comments, either Python or Java
    # --> exact is optional, but will either be True or False and False by default
    check_parsed_arguments = parse(check_remaining_arguments)
    # Directly run the check since at least one of the argument's for it is mandatory.
    # This means that the use of check_CountMultipleLineComments would have already failed by this
    # point since argparse will exit the program if a command-line argument is not provided.
    count = check_parsed_arguments.count
    file = check_parsed_arguments.file
    directory = check_parsed_arguments.directory
    language = check_parsed_arguments.language
    node = check_parsed_arguments.node
    exact = check_parsed_arguments.exact
    return invoke.invoke_all_node_checks(
        file,
        directory,
        count,
        language,
        node,
        exact,
    )
