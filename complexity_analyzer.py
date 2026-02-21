import sys
import pycparser
from pycparser.c_ast import FuncDef, For, While, DoWhile, Compound, FuncCall, ID

"""Recursively calculate the maximum loop depth of a given node."""
def max_loop_depth(node, depth=0):
    if isinstance(node, (For, While, DoWhile)):
        body_of_loop = node.stmt
        depth_inside = max_loop_depth(body_of_loop, depth + 1)
        return depth_inside

    if isinstance(node, Compound):
        if node.block_items is None:
            return depth
        best = depth
        for statement in node.block_items:
            d = max_loop_depth(statement, depth)
            if d > best:
                best = d
        return best

    return depth


"""Collect names of all functions that are called directly inside this node."""
def find_functions_called_from(node):
    called_names = set()
    if isinstance(node, FuncCall) and isinstance(node.name, ID):
        called_names.add(node.name.name)
    for _, child in node.children():
        if child is not None:
            called_names |= find_functions_called_from(child)
    return called_names

"""Overall depth for a function. Basically, its own loop depth plus the depth of any function it calls."""
def total_depth(function_name, loop_depth_by_function, functions_called_from, visited=None):
    if visited is None:
        visited = set()
    if function_name in visited:
        return loop_depth_by_function.get(function_name, 0)
    visited.add(function_name)
    depth = loop_depth_by_function.get(function_name, 0)
    for other_name in functions_called_from.get(function_name, []):
        if other_name in loop_depth_by_function:
            d = total_depth(other_name, loop_depth_by_function, functions_called_from, visited)
            depth = max(depth, d)
    visited.discard(function_name)
    return depth


def ast_from_file(filename):
    return pycparser.parse_file(filename)


def find_all_func(ast):
    return [node for node in ast.ext if isinstance(node, FuncDef)]


def analyze_file(filename):
    ast = ast_from_file(filename)
    functions = find_all_func(ast)
    loop_depth_by_function = {}
    functions_called_from = {}

    for funct in functions:
        name = funct.decl.name
        loop_depth_by_function[name] = max_loop_depth(funct.body)
        functions_called_from[name] = find_functions_called_from(funct.body)

    function_complexities = {}
    for funct in functions:
        function_complexities[funct] = total_depth(
            funct.decl.name, loop_depth_by_function, functions_called_from
        )
    print('FUNCTION NAME\tCOMPLEXITY')
    for item in function_complexities:
        depth = function_complexities[item]
        complexity = 'O(1)' if depth == 0 else f'O(n^{depth})'
        print(f'{item.decl.name}\t\t\t{complexity}')


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else 'sample_with_method_call.c'
    # Create AST from source file...
    ast = ast_from_file(path)

    # Identify and store all function nodes
    functions = find_all_func(ast)

    # Analyze each function
    function_complexities = {}
    loop_depth_by_function = {}
    functions_called_from = {}
    for funct in functions:
        name = funct.decl.name
        loop_depth_by_function[name] = max_loop_depth(funct.body)
        functions_called_from[name] = find_functions_called_from(funct.body)
    for funct in functions:
        function_complexities[funct] = total_depth(
            funct.decl.name, loop_depth_by_function, functions_called_from
        )

    # Output
    print('FUNCTION NAME\tCOMPLEXITY')
    for item in function_complexities:
        depth = function_complexities[item]
        complexity = 'O(1)' if depth == 0 else f'O(n^{depth})'
        print(f'{item.decl.name}\t\t\t{complexity}')