# Set Cover Blitz: Minimum Subsets in Least

[![make.fun](https://make.fun/badge/1.svg)](https://make.fun)
[![make.fun](https://make.fun/badge/2.svg)](https://make.fun)
[![make.fun](https://make.fun/badge/3.svg)](https://make.fun)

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