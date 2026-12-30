import ast
from pathlib import Path


def find_files(folder):
    folder = Path(folder)

    if folder.is_file():
        return [folder]

    files = []

    for file in folder.rglob("*.py"):
        files.append(file)

    return sorted(files)


def read_code(path):
    file = open(path)
    text = file.read()
    file.close()

    try:
        return ast.parse(text)
    except SyntaxError:
        print(path, "has a syntax error, it was skipped")
        return None


def get_imports(tree):
    names = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for item in node.names:
                name = item.name

                if item.asname:
                    name = item.asname

                names[name] = item.name

        if isinstance(node, ast.ImportFrom):
            for item in node.names:
                real_name = str(node.module) + "." + item.name
                name = item.name

                if item.asname:
                    name = item.asname

                names[name] = real_name

    return names


def full_name(node, names):
    if isinstance(node, ast.Name):
        if node.id in names:
            return names[node.id]

        return node.id

    if isinstance(node, ast.Attribute):
        before_dot = full_name(node.value, names)
        return before_dot + "." + node.attr

    return ""