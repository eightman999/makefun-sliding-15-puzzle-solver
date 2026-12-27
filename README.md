# makefun-sliding-15-puzzle-solver

[![make.fun u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/eightman999/makefun-sliding-15-puzzle-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/eightman999/makefun-sliding-15-puzzle-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

An entry for [make.fun's u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012).

# Sliding 15-Puzzle Solver

Optimal solver for the 15-puzzle: prints the fewest possible moves for each board in the input file.

Method: IDA* guided by an additive pattern-database heuristic. The 15 tiles are split into three disjoint groups of five; for each group a precomputed table gives the exact minimum number of moves of that group's tiles needed to bring them home (moves of other tiles cost 0), so the sum over the three groups never overestimates the true optimum. The tables were built once by a 0-1 BFS over each group's abstract state space (the five tile positions plus the blank) and are stored in `tables.txt` as one base64-encoded lzma blob per group; `main.py` inflates them at startup. The search maintains the heuristic incrementally and prunes with a transposition table.

