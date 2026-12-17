"""Fastest Python 3.13 maze shortest-path solver.

Reads the only file in /input (<id>.in: mazes separated by one empty
line) and writes one answer per maze to /output/<id>.out: the number
of 4-directional moves in a shortest S->E path, or -1 if unreachable.

Method: bidirectional breadth-first search, one whole level at a
time, always expanding the smaller frontier, over a grid padded
with a wall border (so neighbours need no bounds checks).  One
signed distance list serves both sides and the walls: 1 is a wall
(built at C speed by translating the padded byte grid), 0 is
unvisited, S-side cells hold -(distance + 2) and E-side cells hold
distance + 2.  A meeting edge gives a candidate path length; the
search stops once the two frontier depths prove no shorter path
can still appear.  Wall-free mazes and a clear straight line from
S to E answer with the Manhattan distance at once, which no path
can beat.
"""

import os

_WALL_TABLE = bytes(1 if i == 35 else 0 for i in range(256))


def solve(block):
    """Shortest S->E move count for one maze given as raw bytes."""
    nl = block.find(b"\n")
    cols = nl if nl >= 0 else len(block)
    stride_in = cols + 1
    rows = (len(block) + 1) // stride_in

    s = block.find(b"S")
    e = block.find(b"E")
    sr, sc = divmod(s, stride_in)
    er, ec = divmod(e, stride_in)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1 or b"#" not in block:
        return manhattan
    if sr == er:
        lo, hi = (s, e) if s < e else (e, s)
        if b"#" not in block[lo:hi]:
            return manhattan
    elif sc == ec:
        lo, hi = (s, e) if s < e else (e, s)
        if b"#" not in block[lo:hi:stride_in]:
            return manhattan
    else:
        # Either L-shaped Manhattan route, if clear, is optimal.
        r_lo, r_hi = (sr, er) if sr < er else (er, sr)
        c_lo, c_hi = (sc, ec) if sc < ec else (ec, sc)
        row_s = block[sr * stride_in + c_lo:sr * stride_in + c_hi + 1]
        row_e = block[er * stride_in + c_lo:er * stride_in + c_hi + 1]
        col_s = block[r_lo * stride_in + sc:r_hi * stride_in + sc + 1:stride_in]
        col_e = block[r_lo * stride_in + ec:r_hi * stride_in + ec + 1:stride_in]
        if (b"#" not in row_s and b"#" not in col_e) or (
            b"#" not in col_s and b"#" not in row_e
        ):
            return manhattan

    stride = cols + 2
    grid = bytearray(b"#" * ((rows + 2) * stride))
    view = memoryview(block)
    dst = stride + 1
    src = 0
    for _ in range(rows):
        grid[dst:dst + cols] = view[src:src + cols]
        dst += stride
        src += stride_in
    d = list(grid.translate(_WALL_TABLE))

    start = (sr + 1) * stride + sc + 1
    goal = (er + 1) * stride + ec + 1
    d[start] = -2
    d[goal] = 2
    front_a = [start]
    front_b = [goal]
    depth_a = 0
    depth_b = 0
    best = 1 << 30

    while front_a and front_b:
        if len(front_a) <= len(front_b):
            nxt = []
            append = nxt.append
            nd = -depth_a - 3  # stored value for the new level
            for cell in front_a:
                nb = cell - stride
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v > 1:
                    cand = depth_a + v - 1
                    if cand < best:
                        best = cand
                nb = cell + stride
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v > 1:
                    cand = depth_a + v - 1
                    if cand < best:
                        best = cand
                nb = cell - 1
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v > 1:
                    cand = depth_a + v - 1
                    if cand < best:
                        best = cand
                nb = cell + 1
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v > 1:
                    cand = depth_a + v - 1
                    if cand < best:
                        best = cand
            front_a = nxt
            depth_a += 1
        else:
            nxt = []
            append = nxt.append
            nd = depth_b + 3  # stored value for the new level
            for cell in front_b:
                nb = cell - stride
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v < 0:
                    cand = depth_b - v - 1
                    if cand < best:
                        best = cand
                nb = cell + stride
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v < 0:
                    cand = depth_b - v - 1
                    if cand < best:
                        best = cand
                nb = cell - 1
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v < 0:
                    cand = depth_b - v - 1
                    if cand < best:
                        best = cand
                nb = cell + 1
                v = d[nb]
                if v == 0:
                    d[nb] = nd
                    append(nb)
                elif v < 0:
                    cand = depth_b - v - 1
                    if cand < best:
                        best = cand
            front_b = nxt
            depth_b += 1
        if best <= depth_a + depth_b + 1:
            break

    return best if best < (1 << 30) else -1


def main():
    names = os.listdir("/input")
    name = names[0]
    for candidate in names:
        if candidate.endswith(".in"):
            name = candidate
            break
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(block)) for block in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
