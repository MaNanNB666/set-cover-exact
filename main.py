"""Exact set-cover benchmark solver in pure Python.

Reads T cases from stdin.  Each case: U M, then M subsets as
k followed by k indices in [0, U).  Prints the size of a
smallest cover of the U elements, or -1 when none exists.
Search is branch and bound on the least-covered element,
pruned by a greedy upper bound, a max-gain lower bound and
memoised uncovered masks.
"""
import sys

sys.setrecursionlimit(100000)


def bits(x):
    return x.bit_count()


def greedy_bound(full, masks):
    uncovered, taken = full, 0
    while uncovered:
        pick = max(masks, key=lambda m: bits(m & uncovered))
        if not pick & uncovered:
            return None
        uncovered &= ~pick
        taken += 1
    return taken


def solve_one(universe, raw_masks):
    full = (1 << universe) - 1
    if not full:
        return 0
    masks = []
    for m in sorted({m & full for m in raw_masks if m & full},
                    key=bits, reverse=True):
        if not any(m | k == k for k in masks):
            masks.append(m)
    covered = 0
    for m in masks:
        covered |= m
    if covered != full:
        return -1
    best = [greedy_bound(full, masks)]  # feasible upper bound
    memo = {}

    def dfs(uncovered, depth):
        if not uncovered:
            best[0] = min(best[0], depth)
            return
        if depth + 1 >= best[0] or memo.get(uncovered, 1 << 30) <= depth:
            return
        widest = max(bits(m & uncovered) for m in masks)
        if not widest or depth + -(-bits(uncovered) // widest) >= best[0]:
            return
        memo[uncovered] = depth
        # Pick the uncovered element with the fewest covering masks.
        options, rest = None, uncovered
        while rest:
            bit = rest & -rest
            rest ^= bit
            covering = [m for m in masks if m & bit]
            if options is None or len(covering) < len(options):
                options = covering
                if len(options) == 1:
                    break
        for m in sorted(options, key=lambda m: bits(m & uncovered),
                        reverse=True):
            dfs(uncovered & ~m, depth + 1)

    dfs(full, 0)
    return best[0]


def main():
    nums = iter(map(int, sys.stdin.buffer.read().split()))
    try:
        cases = next(nums)
    except StopIteration:
        return
    answers = []
    for _ in range(cases):
        universe, count = next(nums), next(nums)
        masks = []
        for _ in range(count):
            mask = 0
            for _ in range(next(nums)):
                mask |= 1 << next(nums)
            masks.append(mask)
        answers.append(str(solve_one(universe, masks)))
    sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
