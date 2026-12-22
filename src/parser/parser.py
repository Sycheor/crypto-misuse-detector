import ast
from pathlib import Path

def find_files(folder):
    files = []
    for file in Path(folder).rglob("*.py"):
        files.append(file)
    files.sort()
    return files

def read_code(path):
    file = open(path)
    text = file.read()
    file.close()

    try:
        tree = ast.parse(text)
        return tree
    except SyntaxError:
        print(path, "has a syntax error, it was skipped")
        return None

def get_imports(tree):
    names = {}
    for node in ast.walk(tree):

        if isinstance(node, ast.Import):
            for item in node.names:
                if item.asname:
                    names[item.asname] = item.name
                else:
                    names[item.name] = item.name

        if isinstance(node, ast.ImportFrom):
            for item in node.names:
                real_name = str(node.module) + "." + item.name
                if item.asname:
                    names[item.asname] = real_name
                else:
                    names[item.name] = real_name

    return names

def full_name(node, names):
    if isinstance(node, ast.Name):
        if node.id in names:
            return names[node.id]
        else:
            return node.id

    if isinstance(node, ast.Attribute):
        before_dot = full_name(node.value, names)
        return before_dot + "." + node.attr

    return ""