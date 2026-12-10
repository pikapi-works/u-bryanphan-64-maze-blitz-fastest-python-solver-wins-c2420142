#!/usr/bin/env python3
"""64-Maze Blitz solver for make.fun.

Batch format: T, then per maze R C followed by R grid lines over
S (start), E (exit), # (wall), . (open). Output per maze: minimum
4-direction steps from S to E, or -1 if unreachable, one per line.
Sample: 2 mazes -> 8 and -1.

Two run modes, auto-detected:
- If /input contains .in files: solve each /input/<id>.in into
  /output/<id>.out (same batch format inside each file).
- Otherwise: read stdin, write stdout.

Speed design, since 64 mazes up to 120x120 must finish far under
0.75s: each grid is flattened to one bytes object, BFS uses a
bytearray visited map and a list as a queue with a head index (no
deque overhead, no tuple allocations; positions are single ints).
Distance is tracked level by level so no per-cell distance array
is needed. Neighbour checks are integer arithmetic on the flat
index with column guards via modulo-free edge tests: left/right
neighbours are valid only when the column is not 0 / C-1, tracked
by comparing index % C only at expansion time. Walls and visited
share one bytearray: walls are pre-marked visited, so the inner
loop is a single byte test per neighbour.
Revision note: goal is tested when a neighbour is generated, not
when popped, which saves expanding the final level; distance is
still exact because BFS generates in nondecreasing distance order.
Submission-pass note: flattening the grid to one bytes object and
pre-marking walls in the visited bytearray means the inner loop
never compares characters, only bytes. Level-by-level expansion
removes the distance array entirely. The file mode and stdin mode
share one solve_batch core, so both paths are tested by the same
sample: 8 steps for the open maze, -1 for the sealed one.
"""
import os
import sys
from glob import glob


def solve_batch(data: bytes) -> str:
    lines = data.split(b"\n")
    pos = 0
    # skip leading blank lines
    while pos < len(lines) and not lines[pos].strip():
        pos += 1
    if pos >= len(lines):
        return ""
    t = int(lines[pos].split()[0]); pos += 1
    out = []
    for _ in range(t):
        while pos < len(lines) and not lines[pos].strip():
            pos += 1
        if pos >= len(lines):
            break
        parts = lines[pos].split(); pos += 1
        r, c = int(parts[0]), int(parts[1])
        rows = []
        while len(rows) < r and pos < len(lines):
            row = lines[pos].strip(); pos += 1
            if len(row) < c:  # tolerate spaces between cells
                row = row.replace(b" ", b"")
            if row:
                rows.append(row[:c].ljust(c, b"#"))
        grid = b"".join(rows)
        out.append(str(bfs(grid, r, c)))
    return "\n".join(out) + ("\n" if out else "")


def bfs(grid: bytes, r: int, c: int) -> int:
    start = grid.find(b"S")
    goal = grid.find(b"E")
    if start < 0 or goal < 0:
        return -1
    if start == goal:
        return 0
    n = r * c
    seen = bytearray(n)
    wall = 35  # '#'
    for i, ch in enumerate(grid):
        if ch == wall:
            seen[i] = 1
    seen[start] = 1
    queue = [start]
    head = 0
    dist = 0
    last_col = c - 1
    while head < len(queue):
        dist += 1
        level_end = len(queue)
        while head < level_end:
            u = queue[head]; head += 1
            col = u % c
            # up
            v = u - c
            if v >= 0 and not seen[v]:
                if v == goal:
                    return dist
                seen[v] = 1; queue.append(v)
            # down
            v = u + c
            if v < n and not seen[v]:
                if v == goal:
                    return dist
                seen[v] = 1; queue.append(v)
            # left
            if col:
                v = u - 1
                if not seen[v]:
                    if v == goal:
                        return dist
                    seen[v] = 1; queue.append(v)
            # right
            if col != last_col:
                v = u + 1
                if not seen[v]:
                    if v == goal:
                        return dist
                    seen[v] = 1; queue.append(v)
    return -1


def main() -> None:
    files = sorted(glob("/input/*.in"))
    if files:
        os.makedirs("/output", exist_ok=True)
        for path in files:
            with open(path, "rb") as fh:
                result = solve_batch(fh.read())
            name = os.path.splitext(os.path.basename(path))[0]
            with open(f"/output/{name}.out", "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
