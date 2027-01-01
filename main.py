from src.parser.parser import find_files, get_imports, read_code
from src.rules.rules import check_r1, check_r2, check_r8, check_r4, check_r3, check_r5, check_r9, check_r6, check_r10, check_r7

path = input("Enter a file or folder path: ")

files = find_files(path)

if not files:
    print("No Python files found at " + path)
    exit()

found = False

for path in files:
    tree = read_code(path)
    if tree is None:
        continue
    names = get_imports(tree)
    for line in check_r1(tree, names):
        print(path, "line", line, "R1 weak algorithm")
        found = True
    for line in check_r2(tree, names):
        print(path, "line", line, "R2 ECB mode")
        found = True
    for line in check_r8(tree, names):
        print(path, "line", line, "R8 certificate checks off")
        found = True
    for line in check_r4(tree, names):
        print(path, "line", line, "R4 weak random")
        found = True
    for line in check_r3(tree, names):
        print(path, "line", line, "R3 hardcoded key")
        found = True
    for line in check_r5(tree, names):
        print(path, "line", line, "R5 fixed IV or nonce")
        found = True
    for line in check_r9(tree, names):
        print(path, "line", line, "R9 private key exposed")
        found = True
    for line in check_r6(tree, names):
        print(path, "line", line, "R6 weak password hashing")
        found = True
    for line in check_r10(tree, names):
        print(path, "line", line, "R10 failed check ignored (needs review)")
        found = True
    for line in check_r7(tree, names):
        print(path, "line", line, "R7 signs but never verifies (needs review)")
        found = True

if not found:
    print("No issues found")
