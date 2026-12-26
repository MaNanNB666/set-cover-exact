import sys
sys.setrecursionlimit(10000)

def solve_one(U, masks):
    full = (1 << U) - 1
    masks = [m for m in set(masks) if m]
    union = 0
    for m in masks: union |= m
    if union != full: return -1
    if full == 0: return 0
    # keep maximal masks only (a subset mask is never better than its superset)
    masks.sort(key=lambda m: -m.bit_count())
    keep = []
    for m in masks:
        if not any(m | k == k for k in keep):
            keep.append(m)
    masks = keep
    # greedy upper bound
    uncovered, ub = full, 0
    while uncovered:
        best = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~best; ub += 1
    best_ans = [ub]
    # sets covering each element
    cover = [[] for _ in range(U)]
    for m in masks:
        x = m
        while x:
            b = x & -x; cover[b.bit_length()-1].append(m); x ^= b
    # conflict mask per element: elements sharing a set with it
    conflict = [0]*U
    for e in range(U):
        c = 0
        for m in cover[e]: c |= m
        conflict[e] = c
    seen = {}
    def lower(uncovered):
        # packing bound: pairwise-incompatible uncovered elements
        cnt, rest = 0, uncovered
        while rest:
            b = rest & -rest; e = b.bit_length()-1
            cnt += 1; rest &= ~conflict[e]
        # size bound
        mx = 1
        for m in masks:
            g = (m & uncovered).bit_count()
            if g > mx: mx = g
        size_lb = -(-uncovered.bit_count() // mx)
        return cnt if cnt > size_lb else size_lb
    def dfs(uncovered, depth):
        if not uncovered:
            if depth < best_ans[0]: best_ans[0] = depth
            return
        if depth + lower(uncovered) >= best_ans[0]: return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth: return
        seen[uncovered] = depth
        # branch on uncovered element with fewest covering sets
        rest, choice = uncovered, None
        while rest:
            b = rest & -rest; e = b.bit_length()-1; rest ^= b
            opts = cover[e]
            if choice is None or len(opts) < len(choice):
                choice = opts
                if len(opts) <= 2: break
        for m in sorted(choice, key=lambda m: -(m & uncovered).bit_count()):
            dfs(uncovered & ~m, depth+1)
    dfs(full, 0)
    return best_ans[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data: return
    it = iter(data); t = next(it); out = []
    for _ in range(t):
        U = next(it); M = next(it); masks = []
        for _ in range(M):
            k = next(it); m = 0
            for _ in range(k): m |= 1 << next(it)
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
