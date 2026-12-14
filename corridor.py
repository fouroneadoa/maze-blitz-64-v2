# Corridor family: serpentine/spiral (few junctions) via corridor-jump
# junction Dijkstra; perfect/braided via flat scalar BFS.
def solve_family(R, C, raw, TAB01, TABW):
    S, N = C + 1, len(raw)
    O = int(raw.translate(TAB01), 2)
    a, b, c, d = O << 1, O >> 1, O << S, O >> S
    s1, c1, s2, c2 = a ^ b, a & b, c ^ d, c & d
    bit0 = s1 ^ s2; bit1 = c1 ^ c2 ^ (s1 & s2)
    bit2 = (c1 & c2) | ((c1 ^ c2) & (s1 & s2))
    J = O & ~(bit1 & ~bit0 & ~bit2)  # open cells of degree != 2
    if J.bit_count() * 20 <= O.bit_count():
        return _corridor(C, raw, TABW, O, J)
    return _scalar(C, raw, TABW)

def _scalar(C, raw, TABW):
    S = C + 1
    vis = bytearray(b"\x01" * S); vis += raw.translate(TABW); vis += b"\x01" * S
    s = raw.find(b"S") + S; e = raw.find(b"E") + S
    vis[s] = 1; q = [s]; ap = q.append; head = d = 0
    while head < len(q):
        end = len(q)
        while head < end:
            x = q[head]; head += 1
            if x == e: return d
            y = x - 1
            if not vis[y]: vis[y] = 1; ap(y)
            y = x + 1
            if not vis[y]: vis[y] = 1; ap(y)
            y = x - S
            if not vis[y]: vis[y] = 1; ap(y)
            y = x + S
            if not vis[y]: vis[y] = 1; ap(y)
        d += 1
    return -1

def _corridor(C, raw, TABW, O, J):
    import bisect, heapq
    S, N = C + 1, len(raw)
    s, e = raw.find(b"S"), raw.find(b"E")
    J |= (1 << (N-1-s)) | (1 << (N-1-e))
    junctions, jset = [], set()
    while J:
        lsb = J & -J; pos = N - lsb.bit_length()
        junctions.append(pos); jset.add(pos); J ^= lsb
    idx = {p: i for i, p in enumerate(junctions)}
    jrow, jcol = {}, {}
    for p in junctions:
        r, cc = divmod(p, S)
        jrow.setdefault(r, []).append(p); jcol.setdefault(cc, []).append(p)
    for v in list(jrow.values()) + list(jcol.values()): v.sort()
    adj = [[] for _ in junctions]
    vis = bytearray(raw.translate(TABW))  # 1 wall, 2 corridor walked
    for jp in junctions:
        jc = jp % S
        for nb in (jp-1, jp+1, jp-S, jp+S):
            if nb < 0 or nb >= N or raw[nb] in (35, 10): continue
            if (nb == jp-1 and jc == 0) or (nb == jp+1 and jc == S-1): continue
            if nb in jset:
                adj[idx[jp]].append((idx[nb], 1)); continue
            if vis[nb] == 2: continue
            prev, cur, length = jp, nb, 1; vis[cur] = 2
            while cur not in jset:
                r, cc = divmod(cur, S); nxt = -1
                if cc > 0 and cur-1 != prev and raw[cur-1] not in (35, 10): nxt = cur-1
                elif cc < S-1 and cur+1 != prev and raw[cur+1] not in (35, 10): nxt = cur+1
                elif cur >= S and cur-S != prev and raw[cur-S] not in (35, 10): nxt = cur-S
                elif cur+S < N and cur+S != prev and raw[cur+S] not in (35, 10): nxt = cur+S
                if nxt < 0: break
                if nxt == cur+1 or nxt == cur-1:
                    dx = 1 if nxt == cur+1 else -1
                    rs, re_ = r*S, r*S+S-1
                    if dx == 1:
                        f = raw.find(b"#", cur, re_); end = f-1 if f >= 0 else re_-1
                        lst = jrow.get(r, []); i = bisect.bisect_right(lst, cur)
                        tgt = lst[i] if i < len(lst) and lst[i] <= end else end
                    else:
                        f = raw.rfind(b"#", rs, cur); end = f+1 if f >= 0 else rs
                        lst = jrow.get(r, []); i = bisect.bisect_left(lst, cur)-1
                        tgt = lst[i] if i >= 0 and lst[i] >= end else end
                    if tgt != cur:
                        lo, hi = (cur, tgt) if dx == 1 else (tgt, cur)
                        vis[lo:hi+1] = b"\x02" * (hi-lo+1)
                        length += abs(tgt-cur); prev, cur = tgt-dx, tgt
                    else:
                        prev, cur = cur, nxt; length += 1; vis[cur] = 2
                else:
                    dy = S if nxt == cur+S else -S
                    col = raw[cur::S] if dy > 0 else (raw[cur::-S] if cur else raw[:1])
                    stops = [x for x in (col.find(b"#"), col.find(b"\n")) if x >= 0]
                    steps = min(stops)-1 if stops else len(col)-1
                    end = cur + steps*dy
                    lst = jcol.get(cc, [])
                    if dy > 0:
                        i = bisect.bisect_right(lst, cur)
                        tgt = lst[i] if i < len(lst) and lst[i] <= end else end
                    else:
                        i = bisect.bisect_left(lst, cur)-1
                        tgt = lst[i] if i >= 0 and lst[i] >= end else end
                    if tgt != cur:
                        lo, hi = (cur, tgt) if dy > 0 else (tgt, cur)
                        vis[lo:hi+1:S] = b"\x02" * ((hi-lo)//S+1)
                        length += abs(tgt-cur)//S; prev, cur = tgt-dy, tgt
                    else:
                        prev, cur = cur, nxt; length += 1; vis[cur] = 2
            if cur in jset:
                adj[idx[jp]].append((idx[cur], length))
                adj[idx[cur]].append((idx[jp], length))
    dist = [1 << 30] * len(junctions); si, ei = idx[s], idx[e]
    dist[si] = 0; pq = [(0, si)]
    while pq:
        du, u = heapq.heappop(pq)
        if du != dist[u]: continue
        if u == ei: break
        for v, w in adj[u]:
            if du + w < dist[v]: dist[v] = du + w; heapq.heappush(pq, (dist[v], v))
    return dist[ei] if dist[ei] < (1 << 30) else -1
