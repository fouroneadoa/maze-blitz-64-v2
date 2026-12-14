# Bipartite bitboard BFS: black cells only, two-step moves.
# Odd stride => index parity is the checkerboard colour. Each destination
# mask holds open black cells whose intermediate white cell is open.
def solve_bip(R, C, raw, TAB01):
    S = C + 1
    if S % 2 == 0:
        raw = b"\n\n".join(raw.split(b"\n")) + b"\n"; S = C + 2
    s = raw.find(b"S"); e = raw.find(b"E")
    OB = int(raw[::2].translate(TAB01)[::-1], 2)
    OW = int(raw[1::2].translate(TAB01)[::-1], 2)
    h1, h2 = (S + 1) // 2, (S - 1) // 2
    m = (OB & (OW << 1), OB & OW, OB & (OW << h1), OB & (OW >> h2),
         OB & ((OW << h1) | (OW << 1)), OB & (OW | (OW << h1)),
         OB & ((OW >> h2) | (OW << 1)), OB & (OW | (OW >> h2)))
    def bn(p):
        r, c = divmod(p, S); res = 0
        if c > 0 and raw[p-1] not in (35, 10): res |= 1 << ((p-1)//2)
        if c < S-1 and raw[p+1] not in (35, 10): res |= 1 << ((p+1)//2)
        if p >= S and raw[p-S] not in (35, 10): res |= 1 << ((p-S)//2)
        if p+S < len(raw) and raw[p+S] not in (35, 10): res |= 1 << ((p+S)//2)
        return res
    fa, offa = (1 << (s//2), 0) if s % 2 == 0 else (bn(s), 1)
    fb, offb = (1 << (e//2), 0) if e % 2 == 0 else (bn(e), 1)
    if not fa or not fb: return -1
    if fa & fb: return offa + offb
    open_cells = OB.bit_count() + OW.bit_count()
    keep_bi = open_cells * 10 <= R * C * 7
    tgt = fb; freea = OB & ~fa; freeb = OB & ~fb; da = db = 0
    # Expand the smaller frontier while either stays tiny (a walled pocket
    # dies quickly); then unidirectional unless dense (keep_bi).
    while fa and fb:
        ca, cb = fa.bit_count(), fb.bit_count()
        if ca > 16 and cb > 16 and not keep_bi: break
        if ca <= cb:
            fa = _exp(fa, m, S, h1, h2) & freea; freea ^= fa; da += 1
            if fa & fb: return offa + offb + 2 * (da + db)
        else:
            fb = _exp(fb, m, S, h1, h2) & freeb; freeb ^= fb; db += 1
            if fb & fa: return offa + offb + 2 * (da + db)
    if not fa or not fb: return -1
    while fa:
        if fa & tgt: return offa + offb + 2 * da
        fa = _exp(fa, m, S, h1, h2) & freea; freea ^= fa; da += 1
    return -1


def _exp(f, m, S, h1, h2):
    return (((f << 1) & m[0]) | ((f >> 1) & m[1]) | ((f << S) & m[2])
            | ((f >> S) & m[3]) | ((f << h1) & m[4]) | ((f << h2) & m[5])
            | ((f >> h2) & m[6]) | ((f >> h1) & m[7]))
