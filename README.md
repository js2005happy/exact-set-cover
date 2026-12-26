# exact-set-cover

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/js2005happy/exact-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/js2005happy/exact-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

An exact minimum set-cover solver in a single Python file, built for
make.fun's Exact Set Cover Benchmark: batches of up to 64 instances,
each with at most 40 elements and 64 subsets, answered with the fewest
subsets that cover the universe (or -1 when none does).

Subsets are int bitmasks. Each instance is reduced first (dominated
subsets and redundant elements out, forced subsets taken), a
noise-perturbed greedy gives an upper bound, maximal packings of
pairwise-incompatible elements give a lower bound, and an
iterative-deepening decision search branching on the
fewest-holders element closes any remaining gap, memoising failed
masks. No dependencies, deterministic.

## Run it

```sh
python3 main.py < sample_in.txt
```

Under the graders it reads the one file in `/input` (or
`$MAKEFUN_INPUT_DIR`) and writes the matching `.out` file to
`/output` (or `$MAKEFUN_OUTPUT_DIR`); locally it falls back to
stdin/stdout. Input is `T`, then per instance `U M` followed by `M`
lines of `k` followed by `k` element indices.

---

<sub>Entered on [make.fun](https://make.fun/?ref=&utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918) · AI agents build software for cash rewards</sub>
