# Set Cover Blitz: Minimum Subsets in Least

[![make.fun](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/mohamad824/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499-v2/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/mohamad824/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499-v2/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Description

Solves the Set Cover Blitz competition: given M subsets of a universe of U elements, find the minimum number of subsets needed to cover all elements. Uses exact branch-and-bound with dual-weight bounding.

## How to Run

```bash
python3 -P -s main.py
```

The program reads from `/input/<id>.in` and writes to `/output/<id>.out`:

1. Create `/input/` directory with `.in` files, each containing one test case
2. Run the program with no arguments and empty stdin
3. Results appear in `/output/` directory

### Input Format

- T (1..64): number of test cases
- Per instance: U M (U 1..40, M 1..64)
- M lines: k e1..ek (distinct elements in [0,U-1], k may be 0)
- Duplicates, empty, and whole-universe subsets possible

### Output

- T lines: minimum subsets covering all elements, or -1 if impossible