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


def count_comments_java(node_to_count, types):
    """Count multiline or singleline java comments."""
    if node_to_count == "Comment_Multi":
        return types.count("block_comment")
    else:
        return types.count("line_comment")


def count_comments_python(node_to_count, types, node_list, c):
    """Count python comments, handling how multiline comments are parsed."""
    if node_to_count == "Comment_Single":
        return types.count("comment")
    else:
        comment_count = 0
        for node in node_list:
            if node.type == "string":
                if c[node.start_byte : node.end_byte].startswith('"""'):
                    comment_count += 1
        return comment_count


def count_comments_other(node_to_count, comments):
    """Count multiline or singleline comments from parsed comments."""
    comment_count = 0
    if node_to_count == "Comment_Multi":
        for com in comments:
            if com.startswith("/*"):
                comment_count += 1
    else:
        for com in comments:
            if com.startswith("//"):
                comment_count += 1
    return comment_count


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


def parse_tree_sitter(code, language, node_to_count="Comment_Single"):
    """Use chosen language to parse source code, counting comments by specification."""

    def get_node_types(node, node_types):
        comments = []
        nodes.append(node)
        node_types.append(node.type)
        if node.type == "comment":
            comments.append(code[node.start_byte : node.end_byte])
        for child in node.children:
            comments.extend(get_node_types(child, node_types))
        return comments

    PARSE_LANGUAGE = language_to_parse(language)
    parser = Parser(PARSE_LANGUAGE)
    tree = parser.parse(code.encode("utf-8"))

    nodes = []
    node_types = []
    coms = get_node_types(tree.root_node, node_types)

    if node_to_count in {"Comment_Single", "Comment_Multi"}:
        if language == "Java":
            return count_comments_java(node_to_count, node_types)
        elif language == "Python":
            return count_comments_python(
                node_to_count, node_types, nodes, code
            )
        else:
            return count_comments_other(node_to_count, coms)
    else:
        return count_by_node(node_to_count, language, node_types)


def count_singleline_java_comment(contents):
    """Count the number of singleline Java comments in the code."""
    matches_count = parse_tree_sitter(contents, "Java", "Comment_Single")
    return matches_count, {constants.markers.First: matches_count}


def count_singleline_cpp_comment(contents):
    """Count the number of singleline CPP comments in the code."""
    matches_count = parse_tree_sitter(contents, "CPP", "Comment_Single")
    return matches_count, {constants.markers.First: matches_count}


def count_singleline_c_comment(contents):
    """Count the number of singleline C comments in the code."""
    matches_count = parse_tree_sitter(contents, "C", "Comment_Single")
    return matches_count, {constants.markers.First: matches_count}


def count_singleline_javascript_comment(contents):
    """Count the number of singleline JavaScript comments in the code."""
    matches_count = parse_tree_sitter(contents, "JavaScript", "Comment_Single")
    return matches_count, {constants.markers.First: matches_count}


def count_singleline_python_comment(contents):
    """Count the number of singleline Python comments in the code."""
    matches_count = parse_tree_sitter(contents, "Python", "Comment_Single")
    return matches_count, {constants.markers.First: matches_count}


def count_multiline_java_comment(contents):
    """Count the number of multiline Java comments in the code."""
    matches_count = parse_tree_sitter(contents, "Java", "Comment_Multi")
    return matches_count, {constants.markers.First: matches_count}


def count_multiline_cpp_comment(contents):
    """Count the number of multiline CPP comments in the code."""
    matches_count = parse_tree_sitter(contents, "CPP", "Comment_Multi")
    return matches_count, {constants.markers.First: matches_count}


def count_multiline_c_comment(contents):
    """Count the number of multiline C comments in the code."""
    matches_count = parse_tree_sitter(contents, "C", "Comment_Multi")
    return matches_count, {constants.markers.First: matches_count}


def count_multiline_javascript_comment(contents):
    """Count the number of multiline JavaScript comments in the code."""
    matches_count = parse_tree_sitter(contents, "JavaScript", "Comment_Multi")
    return matches_count, {constants.markers.First: matches_count}


def count_multiline_python_comment(contents):
    """Count the number of multiline Python comments in the code."""
    matches_count = parse_tree_sitter(contents, "Python", "Comment_Multi")
    return matches_count, {constants.markers.First: matches_count}


def count_java_func_def(contents):
    """Count the number of function definitions in the Java code."""
    matches_count = parse_tree_sitter(contents, "Java", "Func_Def")
    return matches_count, {constants.markers.First: matches_count}


def count_cpp_func_def(contents):
    """Count the number of function definitions in the CPP code."""
    matches_count = parse_tree_sitter(contents, "CPP", "Func_Def")
    return matches_count, {constants.markers.First: matches_count}


def count_c_func_def(contents):
    """Count the number of function definitions in the C code."""
    matches_count = parse_tree_sitter(contents, "C", "Func_Def")
    return matches_count, {constants.markers.First: matches_count}


def count_javascript_func_def(contents):
    """Count the number of function definitions in the JavaScript code."""
    matches_count = parse_tree_sitter(contents, "JavaScript", "Func_Def")
    return matches_count, {constants.markers.First: matches_count}


def count_python_func_def(contents):
    """Count the number of function definitions in the Python code."""
    matches_count = parse_tree_sitter(contents, "Python", "Func_Def")
    return matches_count, {constants.markers.First: matches_count}
