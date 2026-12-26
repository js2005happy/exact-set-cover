"""Exact minimum set cover, tuned for small dense batches.

Instances: U <= 40 elements, M <= 64 subsets, up to 64 instances.
Subsets are Python int bitmasks.  Per instance:
  * drop empty / duplicate / dominated subsets and redundant
    elements (an element whose holders include another element's
    holders is covered whenever that element is),
  * take forced subsets (an element in exactly one subset),
  * greedy cover gives an upper bound,
  * maximal packings of pairwise-incompatible elements (no subset
    covers two of them) and the size bound give lower bounds,
  * if they differ, an iterative-deepening decision search
    (can the rest be covered with k subsets?) branches on the
    remaining element contained in the fewest subsets.  That degree
    is static: a subset holding a still-uncovered element cannot
    have been taken yet, so elements can be pre-sorted by degree.
    Every node re-checks a packing bound, choosing each packed
    element to minimise its conflict set within what remains.
Failed masks are memoised with the largest k they failed for.
"""

import os
import sys
from os import listdir, path


def solve_one(universe, masks):
    """Minimum number of masks covering universe, or -1."""
    seen = set()
    uniq = []
    union = 0
    for m in masks:
        if m and m not in seen:
            seen.add(m)
            uniq.append(m)
            union |= m
    if union != universe:
        return -1
    if not universe:
        return 0

    # Reduce: dominated subsets out, redundant elements out, repeat.
    rem_universe = universe
    masks = uniq
    while True:
        masks = [m & rem_universe for m in masks]
        masks = list({m for m in masks if m})
        masks.sort(key=int.bit_count, reverse=True)
        kept = []
        for m in masks:
            for big in kept:
                if m & ~big == 0:
                    break
            else:
                kept.append(m)
        masks = kept
        elems = []
        r = rem_universe
        while r:
            low = r & -r
            elems.append(low.bit_length() - 1)
            r ^= low
        holder_sets = []
        for e in elems:
            bit = 1 << e
            holder_sets.append(
                frozenset(i for i, m in enumerate(masks) if m & bit))
        redundant = 0
        for i, e in enumerate(elems):
            hi = holder_sets[i]
            for j, hj in enumerate(holder_sets):
                if hj < hi or (hj == hi and j < i):
                    redundant |= 1 << e
                    break
        if not redundant:
            break
        rem_universe &= ~redundant
        if not rem_universe:
            return 0

    holders = [None] * 64
    conflict = [0] * 64
    for e in elems:
        bit = 1 << e
        hs = [m for m in masks if m & bit]
        hs.sort(key=int.bit_count, reverse=True)
        holders[e] = hs
        c = 0
        for m in hs:
            c |= m
        conflict[e] = c
    order = sorted(
        elems, key=lambda e: (len(holders[e]), -conflict[e].bit_count()))
    order_bits = [(1 << e, e) for e in order]
    max_size = max(m.bit_count() for m in masks)
    bit_count = int.bit_count

    # Forced subsets first: the first remaining element in degree
    # order has the smallest degree of any remaining element.
    taken = 0
    rem = rem_universe
    while rem:
        for bit, e in order_bits:
            if rem & bit:
                break
        if len(holders[e]) != 1:
            break
        taken += 1
        rem &= ~holders[e][0]
    if not rem:
        return taken

    # Upper bound: greedy, then noise-perturbed greedy restarts.
    # Finding an optimal cover here spares the decision search
    # its most expensive job, finding one itself; the search then
    # only has to prove one fewer impossible.
    greedy = 1 << 30
    seed = 987654321
    trials = 30 if bit_count(rem) > 20 else 8
    for trial in range(trials):
        if trial:
            bonus = []
            for _ in masks:
                seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                bonus.append(seed >> 27)
        else:
            bonus = [0] * len(masks)
        r = rem
        chosen = []
        while r:
            best_j = -1
            best_score = -1
            for j, m in enumerate(masks):
                gain = bit_count(m & r)
                if gain:
                    score = gain * 32 + bonus[j]
                    if score > best_score:
                        best_score = score
                        best_j = j
            chosen.append(masks[best_j])
            r &= ~masks[best_j]
        for m in list(chosen):
            rest = 0
            for other in chosen:
                if other != m:
                    rest |= other
            if rest & rem == rem:
                chosen.remove(m)
        if len(chosen) < greedy:
            greedy = len(chosen)

    def packing_lb(r, cap):
        count = 0
        while r:
            # Packed element with smallest conflict inside r,
            # among the first few remaining in degree order.
            best_e = -1
            best_c = 1 << 30
            checked = 0
            for bit, e in order_bits:
                if r & bit:
                    c = bit_count(conflict[e] & r)
                    if c < best_c:
                        best_c = c
                        best_e = e
                    checked += 1
                    if checked >= 5:
                        break
            count += 1
            if count > cap:
                return count
            r &= ~conflict[best_e]
        return count

    lower = packing_lb(rem, greedy)
    size_lb = -(-bit_count(rem) // max_size)
    if size_lb > lower:
        lower = size_lb
    if lower >= greedy:
        return taken + greedy

    failed = {}
    failed_get = failed.get

    def can(r, k):
        while True:
            if not r:
                return True
            if k <= 0:
                return False
            if k == 1:
                for m in masks:
                    if m & r == r:
                        return True
                return False
            if -(-bit_count(r) // max_size) > k:
                return False
            if failed_get(r, -1) >= k:
                return False
            for bit, e in order_bits:
                if r & bit:
                    break
            options = holders[e]
            if len(options) == 1:
                r &= ~options[0]
                k -= 1
                continue
            break
        if packing_lb(r, k) > k:
            if failed_get(r, -1) < k:
                failed[r] = k
            return False
        # Branch parts widest first; drop contained parts.
        parts = []
        for m in options:
            part = m & r
            for other in parts:
                if part & ~other == 0:
                    break
            else:
                parts = [p for p in parts if p & ~part]
                parts.append(part)
        for part in parts:
            if can(r & ~part, k - 1):
                return True
        if failed_get(r, -1) < k:
            failed[r] = k
        return False

    for k in range(lower, greedy):
        if can(rem, k):
            return taken + k
    return taken + greedy


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    answers = []
    for _ in range(nums[0]):
        u, m = nums[pos], nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(m):
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << nums[pos]
                pos += 1
            masks.append(mask)
        answers.append(str(solve_one((1 << u) - 1, masks)))
    return ("\n".join(answers) + "\n").encode()


def main():
    # Graders: one file in /input, answer to /output with same id.
    # Locally (no /input), fall back to stdin -> stdout.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if path.isdir(in_dir):
        names = [n for n in listdir(in_dir) if n.endswith(".in")]
        if names:
            name = names[0]
            with open(path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            out = solve(data)
            os.makedirs(out_dir, exist_ok=True)
            with open(path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(out)
            return
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
