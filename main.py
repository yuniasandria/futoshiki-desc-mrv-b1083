import os
import sys

POP = [bin(i).count("1") for i in range(512)]
STATIC = {}


def static(n):
    got = STATIC.get(n)
    if got is not None:
        return got
    peers = []
    for r in range(n):
        row = [r * n + c for c in range(n)]
        for c in range(n):
            peers.append(tuple(row[:c] + row[c + 1:] +
                               [x * n + c for x in range(n) if x != r]))
    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]
    unit1 = [i // n for i in range(n * n)]
    unit2 = [n + i % n for i in range(n * n)]
    lessmask = tuple((1 << m) - 2 for m in range(11))
    full = (1 << (n + 1)) - 2
    greatmask = tuple(full & ~((1 << (m + 1)) - 2) for m in range(11))
    got = (peers, units, unit1, unit2, lessmask, greatmask, full)
    STATIC[n] = got
    return got


def solve(n, grid, edges):
    peers, units, unit1, unit2, lessmask, greatmask, full = static(n)
    nn = n * n
    dom = [full] * nn
    less_adj = [[] for _ in range(nn)]
    greater_adj = [[] for _ in range(nn)]
    deg = [0] * nn
    for a, b in edges:
        less_adj[a].append(b)
        greater_adj[b].append(a)
        deg[a] += 1
        deg[b] += 1
    start = []
    seen = bytearray(nn)
    for i, g in enumerate(grid):
        if g:
            dom[i] = 1 << g
            start.append(i)
            seen[i] = 1
    for a, b in edges:
        if not seen[a]:
            seen[a] = 1
            start.append(a)
        if not seen[b]:
            seen[b] = 1
            start.append(b)
    inq = [0] * nn
    dirty_flag = [0] * (2 * n)
    gen = [0]

    def propagate(dom, stack):
        gen[0] += 1
        g = gen[0]
        for i in stack:
            inq[i] = g
        dirty = list(range(2 * n)) if len(stack) > 1 else []
        for u in dirty:
            dirty_flag[u] = g
        while True:
            while stack:
                i = stack.pop()
                inq[i] = 0
                d = dom[i]
                if d & (d - 1) == 0:
                    for p in peers[i]:
                        if dom[p] & d:
                            nd = dom[p] & ~d
                            if not nd:
                                return None
                            dom[p] = nd
                            if inq[p] != g:
                                stack.append(p)
                                inq[p] = g
                            u = unit1[p]
                            if dirty_flag[u] != g:
                                dirty_flag[u] = g
                                dirty.append(u)
                            u = unit2[p]
                            if dirty_flag[u] != g:
                                dirty_flag[u] = g
                                dirty.append(u)
                if less_adj[i]:
                    gm = greatmask[(d & -d).bit_length() - 1]
                    for b in less_adj[i]:
                        nd = dom[b] & gm
                        if nd != dom[b]:
                            if not nd:
                                return None
                            dom[b] = nd
                            if inq[b] != g:
                                stack.append(b)
                                inq[b] = g
                            u = unit1[b]
                            if dirty_flag[u] != g:
                                dirty_flag[u] = g
                                dirty.append(u)
                            u = unit2[b]
                            if dirty_flag[u] != g:
                                dirty_flag[u] = g
                                dirty.append(u)
                if greater_adj[i]:
                    lm = lessmask[d.bit_length() - 1]
                    for a in greater_adj[i]:
                        nd = dom[a] & lm
                        if nd != dom[a]:
                            if not nd:
                                return None
                            dom[a] = nd
                            if inq[a] != g:
                                stack.append(a)
                                inq[a] = g
                            u = unit1[a]
                            if dirty_flag[u] != g:
                                dirty_flag[u] = g
                                dirty.append(u)
                            u = unit2[a]
                            if dirty_flag[u] != g:
                                dirty_flag[u] = g
                                dirty.append(u)
            if not dirty:
                return dom
            todo = dirty
            dirty = []
            for u in todo:
                dirty_flag[u] = 0
                cells = units[u]
                once = 0
                twice = 0
                for i in cells:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                hs = once & ~twice
                if hs:
                    for i in cells:
                        d = dom[i]
                        if d & (d - 1):
                            bit = d & hs
                            if bit and not bit & (bit - 1):
                                dom[i] = bit
                                if inq[i] != g:
                                    stack.append(i)
                                    inq[i] = g
                                u1 = unit1[i]
                                if dirty_flag[u1] != g:
                                    dirty_flag[u1] = g
                                    dirty.append(u1)
                                u2 = unit2[i]
                                if dirty_flag[u2] != g:
                                    dirty_flag[u2] = g
                                    dirty.append(u2)
            if not stack and not dirty:
                return dom

    def search(dom, stack):
        dom = propagate(dom, stack)
        if dom is None:
            return None
        bi = -1
        bc = 99
        bd = -1
        for i, d in enumerate(dom):
            c = POP[d]
            if c > 1 and (c < bc or (c == bc and deg[i] > bd)):
                bc = c
                bi = i
                bd = deg[i]
        if bi < 0:
            return dom
        d = dom[bi]
        while d:
            bit = 1 << (d.bit_length() - 1)
            d ^= bit
            nd = dom[:]
            nd[bi] = bit
            got = search(nd, [bi])
            if got is not None:
                return got
        return None

    sol = search(dom, start)
    return [d.bit_length() - 1 for d in sol]


def run(data):
    nums = list(map(int, data.split()))
    pos = 1
    out = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            edges.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, edges)
        for r in range(n):
            out.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(run(data))
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
