"""Multi-source shortest paths over up to 32 directed road maps.

Reads the single file in /input and writes the matching file in /output
(falling back to stdin/stdout when /input is absent, for local runs).
For each map it prints how many nodes are reachable from the nearest hub
and the sum of those nearest-hub distances.
"""

import os
from _heapq import heappop, heappush

INF = 1 << 62
# Road lengths are at most 10**6 < 2**20, so a road packs into
# (head << 20) | length and the length mask is (1 << 20) - 1.


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    append = out.append
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        if m == 0 or s == n:
            # No roads: only the hubs are reached. Every node a hub:
            # everything is reached at distance zero. Either way the
            # road list (if any) never changes the answer.
            pos += 3 * m
            append(f"{s if m == 0 else n} 0")
            continue

        # Adjacency as a list of lists of packed ints: (head << 20) | w.
        # Self-loops can never shorten a distance, so they are dropped.
        # Strided slices + zip hand the three columns to the loop
        # directly, avoiding per-road index arithmetic on nums; this
        # measured a few percent faster than a cursor loop on an
        # 80k-road synthetic input (see README).
        adj = [[] for _ in range(n)]
        end = pos + 3 * m
        for u, v, w in zip(
            nums[pos:end:3], nums[pos + 1:end:3], nums[pos + 2:end:3]
        ):
            if u != v:
                adj[u].append((v << 20) | w)
        pos = end

        # One Dijkstra seeded with every hub at distance zero. Heap
        # entries pack (distance << 13) | node into a single int
        # (n <= 5000 < 8192), so heap comparisons stay cheap and no
        # tuple is ever built. Zero-length roads are fine: all lengths
        # are non-negative, which is all Dijkstra needs.
        dist = [INF] * n
        heap = []
        for h in hubs:
            dist[h] = 0
            heap.append(h)
        # Hubs are distinct and all keys are < 8192, so the list is
        # already a valid heap; no heapify pass is needed.
        count = 0
        total = 0
        pop = heappop
        push = heappush
        while heap:
            key = pop(heap)
            d = key >> 13
            u = key & 8191
            if d != dist[u]:
                continue  # outdated entry; u settled with less
            count += 1
            total += d
            if count == n:
                break  # every node settled; stale entries remain only
            for e in adj[u]:
                nd = d + (e & 1048575)  # (1 << 20) - 1, inlined
                v = e >> 20
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "w", encoding="utf-8") as fh:
            fh.write(result)
    else:
        import sys

        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
