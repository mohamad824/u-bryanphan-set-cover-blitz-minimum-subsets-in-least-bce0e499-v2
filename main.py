import sys
import os


def solve_instance(U, subsets):
    """Exact minimum set cover. Returns count or -1."""
    full = (1 << U) - 1

    raw = []
    for elements in subsets:
        m = 0
        for e in elements:
            m |= 1 << e
        if m:
            raw.append(m)
    if U == 0:
        return 0
    if not raw:
        return -1

    union_all = 0
    for m in raw:
        union_all |= m
    if union_all != full:
        return -1

    # Deduplicate.
    raw = list(dict.fromkeys(raw))

    # Dominance reduction: drop masks that are subsets of a kept mask.
    raw.sort(key=lambda m: m.bit_count(), reverse=True)
    masks = []
    for m in raw:
        is_sub = False
        for k in masks:
            if (m | k) == k:
                is_sub = True
                break
        if not is_sub:
            masks.append(m)

    # Essential reduction fixpoint: any element covered by exactly one mask
    # forces that mask into the cover. Repeat with dominance re-reduction.
    remaining = full
    chosen = 0
    while masks:
        freq = {}
        owner = {}
        for i, m in enumerate(masks):
            mm = m & remaining
            if not mm:
                continue
            while mm:
                lsb = mm & -mm
                e = lsb.bit_length() - 1
                if e in freq:
                    freq[e] += 1
                else:
                    freq[e] = 1
                    owner[e] = i
                mm ^= lsb
        if not freq:
            break

        ess = 0
        for e, c in freq.items():
            if c == 1:
                ess |= 1 << e

        if ess:
            chosen_masks = []
            seen_owner = set()
            mm2 = ess
            while mm2:
                lsb = mm2 & -mm2
                e = lsb.bit_length() - 1
                i = owner[e]
                if i not in seen_owner:
                    seen_owner.add(i)
                    chosen_masks.append(masks[i])
                mm2 ^= lsb
            for m in dict.fromkeys(chosen_masks):
                chosen += 1
                remaining &= ~m
            if remaining == 0:
                return chosen
            new_masks = []
            for m in masks:
                mm = m & remaining
                if mm:
                    new_masks.append(mm)
            masks = new_masks
            masks.sort(key=lambda m: m.bit_count(), reverse=True)
            reduced = []
            for m in masks:
                if not any((m | k) == k for k in reduced):
                    reduced.append(m)
            masks = reduced
            if not masks:
                break
        else:
            break

    if remaining == 0:
        return chosen

    # Compress remaining universe to dense indices 0..u-1.
    elems = []
    mm = remaining
    while mm:
        lsb = mm & -mm
        elems.append(lsb.bit_length() - 1)
        mm ^= lsb
    u = len(elems)
    index = {e: i for i, e in enumerate(elems)}
    full_d = (1 << u) - 1

    d_masks = []
    for m in masks:
        dm = 0
        mm = m & remaining
        while mm:
            lsb = mm & -mm
            dm |= 1 << index[lsb.bit_length() - 1]
            mm ^= lsb
        if dm:
            d_masks.append(dm)
    d_masks = list(dict.fromkeys(d_masks))
    d_masks.sort(key=lambda m: m.bit_count(), reverse=True)
    reduced = []
    for m in d_masks:
        if not any((m | k) == k for k in reduced):
            reduced.append(m)
    d_masks = reduced

    if not d_masks:
        return -1

    # DP over masks for small universes (fast exact path).
    if u > 0:
        cost = (1 << u) * len(d_masks)
        if cost <= 2_000_000:
            size = 1 << u
            INF = 10 ** 9
            f = [INF] * size
            f[0] = 0
            elem_masks = [[] for _ in range(u)]
            for m in d_masks:
                mm = m
                while mm:
                    lsb = mm & -mm
                    e = lsb.bit_length() - 1
                    elem_masks[e].append(m)
                    mm ^= lsb
            for mask in range(1, size):
                lb = mask & -mask
                e = lb.bit_length() - 1
                best = INF
                for s in elem_masks[e]:
                    v = f[mask & ~s]
                    if v + 1 < best:
                        best = v + 1
                f[mask] = best
            return chosen + f[full_d]

    # Branch and bound for larger universes.
    elem_masks = [[] for _ in range(u)]
    for m in d_masks:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            elem_masks[e].append(m)
            mm ^= lsb
    max_set_size = max(m.bit_count() for m in d_masks)
    masks_sorted = sorted(d_masks, key=lambda m: m.bit_count(), reverse=True)

    def greedy_cover():
        uncovered = full_d
        cover = []
        while uncovered:
            best = None
            best_cnt = -1
            for m in masks_sorted:
                cnt = (uncovered & m).bit_count()
                if cnt > best_cnt:
                    best_cnt = cnt
                    best = m
            if best is None:
                break
            cover.append(best)
            uncovered &= ~best
        return cover

    base_cover = greedy_cover()
    UB = len(base_cover)
    # Local search: try dropping each chosen set, re-greedily cover the rest.
    for drop_idx in range(len(base_cover)):
        uncovered = full_d
        kept = 0
        for j, m in enumerate(base_cover):
            if j != drop_idx:
                uncovered &= ~m
                kept += 1
        count = kept
        while uncovered:
            best = None
            best_cnt = -1
            for m in masks_sorted:
                cnt = (uncovered & m).bit_count()
                if cnt > best_cnt:
                    best_cnt = cnt
                    best = m
            if best is None:
                count = 10 ** 9
                break
            uncovered &= ~best
            count += 1
        if count < UB:
            UB = count
    if UB <= 1:
        return chosen + UB

    # Co-coverability block per element (for packing lower bound).
    co_block = [0] * u
    for e in range(u):
        block = 1 << e
        for m in elem_masks[e]:
            block |= m
        co_block[e] = block

    def packing_lb(uncovered):
        cnt = 0
        avail = uncovered
        while avail:
            lsb = avail & -avail
            e = lsb.bit_length() - 1
            cnt += 1
            avail &= ~co_block[e]
        return cnt

    global_lb = packing_lb(full_d)
    if global_lb >= UB:
        return chosen + UB

    sys.setrecursionlimit(100000)

    def can_cover(limit):
        memo = {}

        def dfs(uncovered, depth):
            if uncovered == 0:
                return True
            rem = limit - depth
            if rem <= 0:
                return False
            prev = memo.get(uncovered)
            if prev is not None and depth >= prev:
                return False
            memo[uncovered] = depth
            if depth + packing_lb(uncovered) > limit:
                return False
            pc = uncovered.bit_count()
            if pc > rem * max_set_size:
                return False
            # Rarest-element branching (DLX-style).
            best_e = -1
            best_freq = 10 ** 9
            mm = uncovered
            while mm:
                lsb = mm & -mm
                e = lsb.bit_length() - 1
                f = len(elem_masks[e])
                if f < best_freq:
                    best_freq = f
                    best_e = e
                    if f == 1:
                        break
                mm ^= lsb
            e = best_e
            cand = [m for m in elem_masks[e] if m & uncovered]
            cand.sort(key=lambda m: m.bit_count(), reverse=True)
            for m in cand:
                if dfs(uncovered & ~m, depth + 1):
                    return True
            return False

        return dfs(full_d, 0)

    answer = UB
    for limit in range(UB - 1, global_lb - 1, -1):
        if can_cover(limit):
            answer = limit
            UB = limit
        else:
            break
    return chosen + answer


def _run(tokens):
    """Parse tokens and return list of result ints."""
    pos = 0
    T = int(tokens[pos]); pos += 1
    results = []
    for _ in range(T):
        U = int(tokens[pos]); pos += 1
        M = int(tokens[pos]); pos += 1
        subsets = []
        for _ in range(M):
            k = int(tokens[pos]); pos += 1
            elements = []
            for _ in range(k):
                elements.append(int(tokens[pos])); pos += 1
            subsets.append(elements)
        results.append(solve_instance(U, subsets))
    return results


def main():
    data = sys.stdin.read()
    tokens = data.split()
    if tokens:
        results = _run(tokens)
        out = '\n'.join(str(r) for r in results)
        if out:
            sys.stdout.write(out + '\n')
        return

    # Grader mechanism fallback: read /input/<id>.in, write /output/<id>.out.
    input_dir = '/input'
    if not os.path.isdir(input_dir):
        return
    files = sorted(f for f in os.listdir(input_dir) if f.endswith('.in'))
    if not files:
        return
    with open(os.path.join(input_dir, files[0])) as f:
        input_data = f.read()
    tokens = input_data.split()
    results = _run(tokens)
    output_dir = '/output'
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    output_file = files[0].replace('.in', '.out')
    with open(os.path.join(output_dir, output_file), 'w') as f:
        for r in results:
            f.write(str(r) + '\n')


if __name__ == '__main__':
    main()
