"""Fast exact minimum-spanning-tree solver (Kruskal).

Reads the graph from /input/<id>.in (the only file in /input) and writes
the MST total weight, or -1 when disconnected, to /output/<id>.out.
Standard input/output are unused. Python 3.13, standard library only.

Speed notes: the input is parsed in one C-level pass (bytes.split + map),
each edge is packed into a single int (w << 32 | u << 16 | v, valid as
n <= 50000 < 2**16), so sorting compares plain ints instead of tuples;
union-find runs inline with path halving and union by size. Loops need
no special case: a loop's two ends already share a root, so it is skipped.
"""

import os

# The grader mounts the case at /input and the answers at /output, and also
# hands those paths over as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (in a
# container both hold the mount paths themselves, so this is identical
# there; the process driver points them at its scratch dirs instead).
INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    names = os.listdir(INPUT_DIR)
    in_name = names[0]
    with open(INPUT_DIR + "/" + in_name, "rb") as f:
        data = f.read()

    nums = map(int, data.split())
    n = next(nums)
    next(nums)  # m, edge count (consumed implicitly by the triples below)

    # One packed int per edge; sorting ints orders by (weight, u, v).
    keys = [(w << 32) | (u << 16) | v for u, v, w in zip(nums, nums, nums)]
    keys.sort()

    par = list(range(n))
    sz = [1] * n
    total = 0
    taken = 0
    need = n - 1

    for k in keys:
        w = k >> 32
        u = (k >> 16) & 0xFFFF
        v = k & 0xFFFF
        # Find with path halving, inlined for speed.
        while par[u] != u:
            par[u] = par[par[u]]
            u = par[u]
        ru = u
        while par[v] != v:
            par[v] = par[par[v]]
            v = par[v]
        if ru != v:
            if sz[ru] < sz[v]:
                ru, v = v, ru
            par[v] = ru
            sz[ru] += sz[v]
            total += w
            taken += 1
            if taken == need:
                break

    answer = total if taken == need else -1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    with open(OUTPUT_DIR + "/" + out_name, "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
