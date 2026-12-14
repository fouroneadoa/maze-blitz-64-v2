# 64-Maze Blitz: hybrid exact shortest-path solver (stdlib only).
# Small mazes: 1-bit bitboard BFS here. Large mazes delegate to lazy
# modules so each run only compiles what it needs: bip.py (bipartite
# bitboard BFS) or corridor.py (serpentine/spiral + perfect/braided).
# Stride C+1: the newline column is a wall, so shifts never wrap rows.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_t = bytearray(b"1" * 256); _t[35] = _t[10] = 48; TAB01 = bytes(_t)
_t = bytearray(256); _t[35] = _t[10] = 1; TABW = bytes(_t); del _t
_bip = _corr = None

def _uni(C, raw):
    N, S = len(raw), C + 1
    free = int(raw.translate(TAB01), 2)
    f = 1 << (N - 1 - raw.find(b"S")); tgt = 1 << (N - 1 - raw.find(b"E"))
    free &= ~f; d = 0
    while f:
        if f & tgt: return d
        f = ((f << 1) | (f >> 1) | (f << S) | (f >> S)) & free
        free ^= f; d += 1
    return -1

def _solve_one(R, C, raw):
    global _bip, _corr
    cells = R * C
    if cells <= 2500: return _uni(C, raw)
    S = C + 1; s, e = raw.find(b"S"), raw.find(b"E")
    if abs(s//S - e//S) + abs(s % S - e % S) == 1: return 1
    if cells >= 6000:
        # Sampled wall fraction routes the corridor family (perfect,
        # braided, serpentine, spiral all sit at >= ~0.44 walls).
        sample = raw[::max(1, len(raw) // 512)]
        if sample.count(35) * 100 >= len(sample) * 47:
            if _corr is None:
                from corridor import solve_family; _corr = solve_family
            return _corr(R, C, raw, TAB01, TABW)
    if _bip is None:
        from bip import solve_bip; _bip = solve_bip
    return _bip(R, C, raw, TAB01)

def solve(data):
    pos = data.find(b"\n")
    if pos < 0: return ""
    T = int(data[:pos]); pos += 1; out = []
    for _ in range(T):
        eol = data.find(b"\n", pos); sp = data.find(b" ", pos)
        R = int(data[pos:sp]); C = int(data[sp+1:eol]); start = eol + 1
        n = R * (C + 1); raw = data[start:start+n]; pos = start + n
        out.append(str(_solve_one(R, C, raw)))
    return "\n".join(out)

def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or os.environ.get("INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUT_DIR") or "/output"
    try: names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    except OSError: names = []
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh: data = fh.read()
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(solve(data) + "\n")
    else:
        data = sys.stdin.buffer.read()
        if data.strip(): sys.stdout.write(solve(data) + "\n")

if __name__ == "__main__":
    main()
