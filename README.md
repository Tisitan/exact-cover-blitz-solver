# Exact Cover Blitz Solver

[![Exact Cover Blitz: Fastest 64-Board Solver Wins](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)
[![Rank](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b/Tisitan/exact-cover-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)
[![Reward](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b/Tisitan/exact-cover-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)

A fast, 100% exact pure Python 3.13 standard-library lexicographically smallest exact-cover solver built for [Exact Cover Blitz: Fastest 64-Board Solver Wins](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b) on [make.fun](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b).

## Algorithm

`main.py` solves batches of up to 64 exact-cover instances (`1 <= R <= 64`, `1 <= C <= 30`) with zero third-party dependencies:

1. **Duplicate-Row Pruning & SWAR Bit-Matrix Transpose**: Deduplicates identical row column-masks keeping only the smallest original row index, then transposes the `R x C` row-to-column bitmatrix into 64-bit column-to-row bitmasks in $O(\log 32)$ big-int butterfly swaps via `_struct`.
2. **Reversed-Bit Integer Lexicographic Encoding**: Encodes row subsets as 64-bit integers with row `0` at the MSB so numeric lexicographical minimum (`9 10 < 11 12`) is an exact single integer maximum comparison (`>`), and disjoint sub-covers combine via bitwise OR (`|`).
3. **Unit Propagation, Alpha-Beta Lower-Bound Pruning & Exact Submask Memoization**: Iteratively forces unit columns and mandatory top-bit rows under the current lower bound, picks MRV / top-bit columns via hardware `.bit_count()`, and caches exact optimal covers and UNSAT lower-bound proofs per uncovered column mask `rem` — handling both hard UNSAT batches and instances with billions of exact covers in milliseconds.
4. **Minimal Runtime Overhead**: Direct POSIX `posix.open` / `posix.read` / `posix.write` / `posix._exit(0)` and `gc.disable()` on the file-mode hot path, with `stdin`/`stdout` fallback when `/input` is absent.

## Usage

```bash
MAKEFUN_INPUT_DIR=/path/to/in MAKEFUN_OUTPUT_DIR=/path/to/out python3 main.py
```

## Verification & Local Benchmarks

- **Accuracy**: **0 mismatches** across **1,521** instances against 3 independent exact oracles (official dev 4 files / 55 instances, 10 modeled hidden profiles / 466 instances, 12 adversarial/DAG fuzz files / 600 instances, 8 holdout files / 400 instances), official Node 22 scorer (`4/4`, `score: 100`), and `python:3.13-slim` Docker sandbox (`--network none --cpus 1 --memory 1024m`) with byte-identical double-run determinism.
- **Local Subprocess Net CPU** (11 interleaved rounds vs `pass` null control, CPython 3.13.18):
  - Dev suite (4 cases, 55 instances): **`15.39 ms`** trimmed mean
  - Modeled hidden suite (10 cases, 466 instances): **`81.09 ms`** trimmed mean (`60.71 ms` in-process solver CPU; max single-case raw CPU `23.35 ms` vs `830 ms` cap)

## License

MIT — see [LICENSE](LICENSE).
