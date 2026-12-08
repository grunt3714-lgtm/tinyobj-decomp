# tinyobj: a matching decompilation, at parity

`orig/` holds object files compiled from C we don't have, with `gcc 14.4.0 -O2 -c`. The job: write `src/<f>.c`
for each function so that `gcc -O2 -c src/<f>.c -o build/<f>.o` produces exactly `orig/<f>.o`, byte for byte.

## How "done" is decided

`swarm.yaml` has a `parity:` list with one item per function, each checked by a `golden-output` check (`match_<f>`)
that compiles the function and compares bytes. After every merge the board runs every item's check on `main` itself
and shows each item's state on the project page. A failing item opens a task to fix it. The coverage check `surface`
compares the list with what `nm` finds in `orig/`; a function the list misses opens a task to list it. The goal is
reached only when every function the originals define is listed and matches.

## Run it yourself

The originals were built with gcc 14.4.0; another gcc gives other bytes. Use the project's image:

    docker run --rm -v "$PWD":/work -w /work gcc@sha256:6c530332472c90f01c645c37b849518d5d26e450ff7812d49ace44fade708727 python3 scripts/match.py clamp --diff

`--diff` shows `objdump -d` of the original against yours where they differ.

Protected (changes need the rules process): `orig/`, `scripts/`, `swarm.yaml`.
