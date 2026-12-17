[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/pimeen-cloud/ol-road32/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/pimeen-cloud/ol-road32/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

# 32 Road Networks — fastest Python shortest paths

Entry for the make.fun competition "32 Road Networks: Fastest Python
Shortest Paths". `main.py` (Python 3, standard library only) reads the
single test file from `/input/<id>.in` and writes one answer line per
map to `/output/<id>.out`: the number of nodes reachable from the
nearest dispatch hub and the sum of their shortest distances. When
`/input` is absent it falls back to stdin/stdout so the sample can be
run locally.

## Approach

- **One Dijkstra per map, seeded with all hubs at distance 0.** Running
  a search per hub would repeat the same work up to ten times; seeding
  every hub into a single frontier computes nearest-hub distances
  directly.
- **Fast parsing.** The whole file is split once and converted with
  `map(int, ...)` over the byte tokens, then consumed through a single
  cursor — no per-line handling.
- **Packed integers everywhere.** Each road is stored as one int,
  `(head << 20) | length` (lengths are at most 10^6 < 2^20), in a
  list-of-lists adjacency. Heap entries are also single ints,
  `(distance << 13) | node` (at most 5000 nodes < 8192), so the heap
  never compares tuples. Self-loops are dropped while building the
  adjacency since they can never shorten a distance.
- **Cheap heap import.** `heappush`/`heappop` come from `_heapq`, the
  C accelerator behind `heapq`, avoiding the compile cost of the
  Python wrapper module on every run. The initial hub list needs no
  heapify: distinct hub indices below 8192 already form a valid heap.
- **Settle-time accounting.** Reachable count and distance sum are
  accumulated when a node is popped with its final distance (stale
  heap entries are skipped by comparing against the distance array),
  so there is no final scan over all nodes. Zero-length roads need no
  special case — Dijkstra only requires non-negative lengths.
- **Trivial maps short-circuit.** A map with no roads answers with its
  hub count, and a map where every node is a hub answers `N 0`,
  without building an adjacency at all.

## Verification

- All three public examples (`ex1-brief`, `ex2-edges`, `p1-practice`)
  reproduce the reference output exactly.
- 400 randomized trials (1–6 maps each, up to 40 nodes / 200 roads,
  including zero-length-heavy, all-zero, self-loop-only, long-road
  ~10^6, and disconnected styles) match an independent Bellman–Ford
  reference with zero mismatches.

## Measured performance

Local machine, whole process including Python startup, best/median of
3 runs, against the 0.75 s per-test cap (hidden tests hold roughly
30k–80k roads in total):

| Synthetic test | Roads | Time |
| --- | ---: | ---: |
| Two largest maps (5000 nodes) + one 4000-node map | 75k | 152 / 181 ms |
| Dense small maps (300 nodes, 25k roads each ×3) | 75k | 122 / 125 ms |
| 32 maps of 1200 nodes | 80k | 184 / 188 ms |
| Zero-heavy maps (lengths 0–5) | 50k | 114 / 116 ms |
| Chains with shortcuts (4000 nodes ×4) | ~80k | 160 / 189 ms |
| Public practice example | — | 97 ms |

A local-binding micro-variant of the inner loop was benchmarked as a
revision candidate and showed no improvement, so the simpler form was
kept.

## Revision (post-rejection fix)

The first submission was rejected for a committed `__pycache__` file
and for insufficient revision history. Fixes: `__pycache__` removed
from the repo, a `.gitignore` covering `__pycache__/` and `*.pyc`
added, and `main.py` genuinely revised:

- Adjacency build now iterates strided slices with `zip`
  (`nums[pos:end:3]`, `nums[pos+1:end:3]`, `nums[pos+2:end:3]`)
  instead of per-road cursor index arithmetic.
- Dijkstra binds `heappop`/`heappush` to locals, inlines the length
  mask `(1 << 20) - 1`, and stops as soon as every node is settled
  instead of draining stale heap entries.

Measured on a synthetic 80k-road input (32 maps × 1200 nodes × 2500
roads), `solve()` in-process, best/median of 7 runs, interleaved
before/after on the same machine: before 99.7–101.3 / 102.7–103.6 ms,
after 95.4–97.0 / 97.4–99.2 ms — about 5% faster, far under the
0.75 s cap. Re-verified after the revision: all three kit examples
exact, and 300 randomized trials (zero-heavy, all-zero, self-loop,
~10^6-length, and general styles) match a Bellman–Ford reference with
zero mismatches.
