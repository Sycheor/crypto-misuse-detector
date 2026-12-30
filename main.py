from src.parser.parser import find_files, get_imports, read_code
from src.rules.rules import check_r1, check_r2, check_r8, check_r4, check_r3, check_r5, check_r9, check_r6, check_r10, check_r7

for path in find_files("dataset/samples/dev"):
    tree = read_code(path)
    if tree is None:
        continue
    names = get_imports(tree)
    for line in check_r1(tree, names):
        print(path, "line", line, "R1 weak algorithm")
    for line in check_r2(tree, names):
        print(path, "line", line, "R2 ECB mode")
    for line in check_r8(tree, names):
        print(path, "line", line, "R8 certificate checks off")
    for line in check_r4(tree, names):
        print(path, "line", line, "R4 weak random")
    for line in check_r3(tree, names):
        print(path, "line", line, "R3 hardcoded key")
    for line in check_r5(tree, names):
        print(path, "line", line, "R5 fixed IV or nonce")
    for line in check_r9(tree, names):
        print(path, "line", line, "R9 private key exposed")
    for line in check_r6(tree, names):
        print(path, "line", line, "R6 weak password hashing")
    for line in check_r10(tree, names):
        print(path, "line", line, "R10 failed check ignored (needs review)")
    for line in check_r7(tree, names):
        print(path, "line", line, "R7 signs but never verifies (needs review)")