# Sliding 15-puzzle optimal solver.
# IDA* with an additive pattern-database heuristic: tiles 1..15 are split
# into three disjoint groups of five, and tables.txt holds one pattern
# table per group (base64 of lzma-compressed bytes, one blob per line).
# A table maps an abstract state - the board cells of the group's five
# tiles plus the blank cell - to the exact minimum number of moves of
# that group's tiles that brings them home, where moves of other tiles
# cost 0. Every real move moves exactly one tile and is charged in
# exactly one group, so the sum of the three lookups never
# overestimates; the heuristic is that sum, raised to the Manhattan
# distance when that is larger. During the search the heuristic is
# maintained incrementally (only the moved tile's group is looked up
# again) and a transposition table prunes states already reached at a
# shallower depth. IDA* with an admissible heuristic returns the optimal
# move count.
import base64
import lzma
import os
import sys

GROUPS = ((1, 2, 3, 4, 5), (6, 7, 8, 9, 10), (11, 12, 13, 14, 15))
GROUP_OF = [0] * 16
for _gi, _g in enumerate(GROUPS):
    for _t in _g:
        GROUP_OF[_t] = _gi
GROUP_TILES = [tuple(g) for g in GROUPS]

NEIGHBORS = []
for _cell in range(16):
    _row, _col = divmod(_cell, 4)
    _ns = []
    if _row > 0:
        _ns.append(_cell - 4)
    if _row < 3:
        _ns.append(_cell + 4)
    if _col > 0:
        _ns.append(_cell - 1)
    if _col < 3:
        _ns.append(_cell + 1)
    NEIGHBORS.append(tuple(_ns))

MANHATTAN = [[0] * 16 for _ in range(16)]
for _t in range(1, 16):
    _hr, _hc = divmod(_t - 1, 4)
    for _cell in range(16):
        _r, _c = divmod(_cell, 4)
        MANHATTAN[_t][_cell] = abs(_r - _hr) + abs(_c - _hc)

TABLES = []


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "tables.txt"), "r") as handle:
        lines = [ln.strip() for ln in handle if ln.strip()]
    for ln in lines[:3]:
        TABLES.append(lzma.decompress(base64.b64decode(ln)))


def group_value(gi, pos):
    g = GROUP_TILES[gi]
    p1 = pos[g[0]]
    p2 = pos[g[1]]
    p3 = pos[g[2]]
    p4 = pos[g[3]]
    p5 = pos[g[4]]
    d2 = p2 - (1 if p1 < p2 else 0)
    d3 = p3 - (1 if p1 < p3 else 0) - (1 if p2 < p3 else 0)
    d4 = p4 - (1 if p1 < p4 else 0) - (1 if p2 < p4 else 0) - (1 if p3 < p4 else 0)
    d5 = p5 - (1 if p1 < p5 else 0) - (1 if p2 < p5 else 0) - (1 if p3 < p5 else 0) - (1 if p4 < p5 else 0)
    blank = pos[0]
    db = blank
    if p1 < blank:
        db -= 1
    if p2 < blank:
        db -= 1
    if p3 < blank:
        db -= 1
    if p4 < blank:
        db -= 1
    if p5 < blank:
        db -= 1
    return TABLES[gi][((((p1 * 15 + d2) * 14 + d3) * 13 + d4) * 12 + d5) * 11 + db]


def solve(board):
    pos = [0] * 16
    for cell, tile in enumerate(board):
        pos[tile] = cell
    board = list(board)
    pdb = [group_value(gi, pos) for gi in range(3)]
    man = 0
    for t in range(1, 16):
        man += MANHATTAN[t][pos[t]]
    h0 = pdb[0] + pdb[1] + pdb[2]
    if man > h0:
        h0 = man
    if h0 == 0:
        return 0
    key = 0
    for cell, tile in enumerate(board):
        key |= tile << (4 * cell)
    seen = {}
    bound = h0
    while True:
        next_bound = [10 ** 9]
        found = _search(board, pos, pdb, man, key, seen, pos[0], -1, 0, bound, next_bound)
        if found is not None:
            return found
        bound = next_bound[0]
        seen.clear()


def _search(board, pos, pdb, man, key, seen, blank, prev_blank, g, bound, next_bound):
    h = pdb[0] + pdb[1] + pdb[2]
    if man > h:
        h = man
    f = g + h
    if f > bound:
        if f < next_bound[0]:
            next_bound[0] = f
        return None
    if h == 0:
        return g
    prev_g = seen.get(key)
    if prev_g is not None and prev_g <= g:
        return None
    seen[key] = g
    for nb in NEIGHBORS[blank]:
        if nb == prev_blank:
            continue
        tile = board[nb]
        gi = GROUP_OF[tile]
        old_val = pdb[gi]
        board[blank] = tile
        board[nb] = 0
        pos[tile] = blank
        pos[0] = nb
        pdb[gi] = group_value(gi, pos)
        nman = man + MANHATTAN[tile][blank] - MANHATTAN[tile][nb]
        nkey = key + (tile << (4 * blank)) - (tile << (4 * nb))
        found = _search(board, pos, pdb, nman, nkey, seen, nb, blank, g + 1, bound, next_bound)
        if found is not None:
            return found
        pdb[gi] = old_val
        board[blank] = 0
        board[nb] = tile
        pos[tile] = nb
        pos[0] = blank
    return None


def main():
    load_tables()
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(input_dir))
    if not names:
        return
    name = names[0]
    with open(os.path.join(input_dir, name), "r") as handle:
        numbers = [int(x) for x in handle.read().split()]
    answers = []
    for i in range(0, len(numbers), 16):
        board = numbers[i:i + 16]
        if len(board) < 16:
            break
        answers.append(str(solve(board)))
    output_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, output_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    sys.exit(main())
