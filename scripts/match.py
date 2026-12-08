"""Does src/<f>.c compile to the original's bytes?

    python3 scripts/match.py <function> [<function> ...] [--diff]

Compiles each with `gcc -O2 -c src/<f>.c -o build/<f>.o` (exactly what the board runs) and compares with
orig/<f>.o byte for byte. Prints TAP. --diff shows `objdump -d` of the original next to yours where they differ.
The originals were built with gcc 14.4.0: another gcc gives other bytes, so run this in the project's image
(README.md)."""
import difflib
import os
import subprocess
import sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
show = "--diff" in sys.argv
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ver = subprocess.run(["gcc", "-dumpfullversion"], capture_output=True, text=True).stdout.strip()
if ver != "14.4.0":
    print(f"# warning: gcc {ver or '?'} here, the originals were built with 14.4.0; results will differ. "
          "Run this in the project's image (README.md).", file=sys.stderr)
os.makedirs(os.path.join(root, "build"), exist_ok=True)
print(f"1..{len(args)}")
bad = 0


def disasm(path):
    r = subprocess.run(["objdump", "-d", "--no-show-raw-insn", path], capture_output=True, text=True)
    return [line for line in r.stdout.splitlines()[3:]]


for i, f in enumerate(args, 1):
    src, obj, orig = f"src/{f}.c", f"build/{f}.o", f"orig/{f}.o"
    if not os.path.isfile(os.path.join(root, src)):
        print(f"not ok {i} - {f} # {src} does not exist")
        bad += 1
        continue
    r = subprocess.run(["gcc", "-O2", "-c", src, "-o", obj], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"not ok {i} - {f} # does not compile\n" + "".join(f"# {x}\n" for x in r.stderr.splitlines()), end="")
        bad += 1
        continue
    same = open(os.path.join(root, obj), "rb").read() == open(os.path.join(root, orig), "rb").read()
    bad += not same
    print(f"{'ok' if same else 'not ok'} {i} - {f}")
    if not same and show:
        for line in difflib.unified_diff(disasm(os.path.join(root, orig)), disasm(os.path.join(root, obj)),
                                         "original", "yours", lineterm="", n=2):
            print("# " + line)
sys.exit(1 if bad else 0)
