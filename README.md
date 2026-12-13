# Exact Cover Blitz Solver

[![Exact Cover Blitz: Fastest 64-Board Solver Wins](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)
[![Rank](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b/Tisitan/exact-cover-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)
[![Reward](https://make.fun/badge/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b/Tisitan/exact-cover-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-exact-cover-blitz-fastest-64-board-solver-8304666b)

This Python 3.13 solver finds the lexicographically smallest exact cover of each board in a batch. It uses only the standard library.

## Usage

Put one `<id>.in` file in the input directory and create the output directory. The solver writes `<id>.out`. The directories default to `/input` and `/output`.

```bash
MAKEFUN_INPUT_DIR=/path/to/in MAKEFUN_OUTPUT_DIR=/path/to/out python3.13 -P -s main.py
```

## How the search works

The parser converts the batch to bytes, using a distinct delimiter for line breaks. Each column gets a bit mask of its rows. The solver computes the columns and compatible rows of each candidate only on first use.

**Ordering.** Row zero gets the most significant bit. Every row covers at least one column, so one exact cover can never be a strict subset of another. At the first differing row, the cover containing that row has the smaller sorted list and the larger integer mask. Maximizing the mask therefore gives the required answer, with exact comparisons across all 64 bits.

**Completeness.** A column with no remaining row makes a branch impossible. A column with one row forces that row. Otherwise the search branches on the rows of a constrained column. It may try an earlier row first, excluding that row from later siblings only after searching its inclusion. This preserves all possible covers. Every recursive call covers at least one new column, so depth is bounded by the 30 columns.

**Pruning.** Every completion is a subset of the selected and available rows, so their union bounds the best possible mask. For the same uncovered columns, a larger partial mask also dominates a smaller one. Any exact completion of the smaller mask is disjoint from both partial covers and would produce a better answer with the larger mask. If that path excluded a row of the completion, its inclusion was already searched in an earlier sibling.

Boards of single-column rows need only the first occurrence of each column, even when billions of covers exist. Uniform row sizes must divide the number of columns. If row zero covers the whole board, it wins immediately.

## Verification & Local Benchmarks

The kit's local process grader scored **100/100** on all four examples. Two independent references agreed on 9,161 boards across 149 batches. The solver matched every expected byte in two runs with different hash seeds and closed standard input and output. Another 74,947 small ordered boards matched exhaustive subset enumeration.

Local measurements used CPython 3.13.17 with `-P -s` on one CPU. Each case ran in a fresh process. Each round randomized the order of the previous solver (`718d155`), this solver, and a `pass` control. The table reports total user and system CPU per suite, trimming 10% of rounds at each end and subtracting the median control. Only the public examples came from the kit. The remaining suites are synthetic.

| Suite | Boards | Rounds | Previous | Current |
| --- | ---: | ---: | ---: | ---: |
| Official examples | 55 | 81 | 10.16 ms | 4.66 ms |
| Ten modeled test families | 466 | 41 | 55.39 ms | 33.36 ms |
| Stress tests | 832 | 27 | 119.50 ms | 61.26 ms |
| Holdout tests | 832 | 21 | 103.18 ms | 65.90 ms |

## License

MIT — see [LICENSE](LICENSE).
