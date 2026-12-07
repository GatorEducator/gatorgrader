"""Check that a file in a directory contains a specified number of a node type."""

import tree_sitter_c as tsC
import tree_sitter_cpp as tsCPP
import tree_sitter_java as tsJava
import tree_sitter_javascript as tsJavaScript
import tree_sitter_python as tsPython
from tree_sitter import Language, Parser

from gator import constants


def language_to_parse(lang):
    """Match language to feed to parser."""
    match lang:
        case "Python":
            return Language(tsPython.language())
        case "Java":
            return Language(tsJava.language())
        case "CPP":
            return Language(tsCPP.language())
        case "C":
            return Language(tsC.language())
        case _:
            return Language(tsJavaScript.language())


def _count_comment_nodes(node_to_count, language, types, node_list):
    """Count comments using the syntax and node types of the chosen language."""
    if language == "Java":
        if node_to_count == "Comment_Multi":
            return types.count("block_comment")
        return types.count("line_comment")
    if language == "Python":
        if node_to_count == "Comment_Single":
            return types.count("comment")
        return sum(
            node.type == "string"
            and node.parent.type == "expression_statement"
            and (
                node.text.decode("utf-8").startswith('"""')
                or node.text.decode("utf-8").startswith("'''")
            )
            for node in node_list
        )
    if node_to_count == "Comment_Multi":
        return sum(
            node.type == "comment"
            and node.text.decode("utf-8").startswith("/*")
            for node in node_list
        )
    return sum(
        node.type == "comment" and node.text.decode("utf-8").startswith("//")
        for node in node_list
    )


def count_by_node(node_to_count, lang, types):
    """Count nodes from list of all nodes in source code by type and language."""
    if node_to_count == "Func_Def":
        match lang:
            case "Python" | "CPP" | "C":
                return types.count("function_definition")
            case "Java":
                return types.count("method_declaration")
            case "JavaScript":
                return types.count("function_declaration")
            case _:
                return 0


def count_function_definitions(contents, language):
    """Count function definitions for a language, returning the entity result."""
    matches_count = parse_tree_sitter(contents, language, "Func_Def")
    return matches_count, {constants.markers.First: matches_count}


def parse_tree_sitter(code, language, node_to_count="Comment_Single"):
    """Use chosen language to parse source code, counting comments by specification."""

    def get_node_types(node, node_types):
        nodes.append(node)
        node_types.append(node.type)
        for child in node.children:
            get_node_types(child, node_types)

    PARSE_LANGUAGE = language_to_parse(language)
    parser = Parser(PARSE_LANGUAGE)
    tree = parser.parse(code.encode("utf-8"))

    nodes = []
    node_types = []
    get_node_types(tree.root_node, node_types)

    if node_to_count in ("Comment_Single", "Comment_Multi"):
        return _count_comment_nodes(node_to_count, language, node_types, nodes)
    else:
        return count_by_node(node_to_count, language, node_types)


def count_comments(contents, language, node_to_count):
    """Count a comment node and return the entity result for a language."""
    matches_count = parse_tree_sitter(contents, language, node_to_count)
    return matches_count, {constants.markers.First: matches_count}
