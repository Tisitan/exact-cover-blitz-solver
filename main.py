import _struct
import gc
import posix

gc.disable()

# ---- lookup tables (all C-level, no per-run loops) -------------------------------
T = b"0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64".split()
S = "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63".split()
P = tuple(1 << i for i in range(64))
M = (0,) + P
CB = dict(zip(T[:30], P[:30]))
IB = dict(zip(T, range(65)))
Z = [0] * 64

# ---- 64x30 -> 30x64 bit-matrix transpose, as 5 delta swaps on one 2048-bit int ----
A = (1 << 2048) - 1
STEPS = []
for i, p in enumerate((0xAAAAAAAA, 0xCCCCCCCC, 0xF0F0F0F0, 0xFF00FF00, 0xFFFF0000)):
    w = 1 << (i + 5)
    STEPS.append((31 << i, p * (((1 << w) - 1) // 0xFFFFFFFF) * (A // ((1 << (2 * w)) - 1))))
STEPS = tuple(STEPS)
_P = _struct.Struct("<64I")
PACK, UNPACK = _P.pack, _P.unpack


def solve(data):
    lines = data.splitlines()
    if not lines:
        return b""
    bget = CB.__getitem__
    iget = IB.__getitem__
    msb = M
    pow2 = P
    rev_pow = P[::-1]
    strs = S
    zeros = Z
    pack, unpack = PACK, UNPACK
    fb = int.from_bytes

    pos = 1
    out = []

    seen = set()
    seen_clear = seen.clear
    seen_add = seen.add
    col = {}
    col_clear = col.clear
    rmask = {}
    rmask_clear = rmask.clear
    compat = {}
    compat_clear = compat.clear
    compat_get = compat.get
    memo = {}
    memo_clear = memo.clear
    memo_get = memo.get
    all_rows = 0
    cols = ()
    fails = 0

    # rows whose mask conflicts with row bit b (memoised on first use)
    def compat_of(b):
        conf = 0
        m = rmask[b]
        while m:
            lsb = m & -m
            conf |= col[lsb]
            m ^= lsb
        cp = all_rows ^ conf
        compat[b] = cp
        return cp

    # Best cover of start_rem weighing MORE than start_lb, or -1.
    # memo[m] >= 0 is the exact optimum of column set m; memo[m] < 0 proves
    # optimum(m) <= -memo[m] - 2, so memo[m] == -1 means m has no cover at all.
    def dfs(start_rem, avail, start_lb):
        nonlocal fails
        if avail <= start_lb:
            return -1
        rem = start_rem
        forced = 0
        cur = start_lb
        cond = False
        while True:
            v = memo_get(rem)
            if v is not None:
                if v >= 0:
                    tot = forced | v
                    if v > cur:
                        memo[start_rem] = tot
                        return tot
                    memo[start_rem] = tot if not cond else -(start_lb + 2)
                    return -1
                if -v - 2 <= cur:
                    memo[start_rem] = -1 if (v == -1 and not cond) else -(start_lb + 2)
                    return -1
            if cur >= 0:
                # a cover above cur must hold every bit of cur that avail can still beat
                if avail <= cur:
                    memo[start_rem] = -(start_lb + 2)
                    return -1
                top = msb[avail.bit_length()]
                if cur >= top:
                    while True:
                        forced |= top
                        rem ^= rmask[top]
                        cp = compat_get(top)
                        if cp is None:
                            cp = compat_of(top)
                        avail &= cp
                        cur ^= top
                        cond = True
                        if avail <= cur:
                            memo[start_rem] = -(start_lb + 2)
                            return -1
                        top = msb[avail.bit_length()]
                        if cur < top:
                            break
                    continue
            bd = 65
            bo = 0
            unit = False
            for cr, cb in cols:
                if not (rem & cb):
                    continue
                o = avail & cr
                d = o.bit_count()
                if d < bd:
                    if d < 2:
                        if not d:
                            fails += 1
                            memo[rem] = -1
                            memo[start_rem] = -1 if not cond else -(start_lb + 2)
                            return -1
                        forced |= o
                        rem ^= rmask[o]
                        cp = compat_get(o)
                        if cp is None:
                            cp = compat_of(o)
                        avail &= cp
                        if cur >= 0:
                            cur -= o
                            if cur < -1:
                                cur = -1
                        unit = True
                    else:
                        bd = d
                        bo = o
            if not unit:
                break
        # prefer a column of the most valuable row still available, so the first
        # dive lands on a low-numbered cover and the bound prunes the rest
        if cur >= 0 or fails < 6:
            top = msb[avail.bit_length()]
            if not (bo & top):
                td = 17
                to = 0
                m = rmask[top]
                while m:
                    lsb = m & -m
                    m ^= lsb
                    o = avail & col[lsb]
                    d = o.bit_count()
                    if d < td:
                        td = d
                        to = o
                if to:
                    bo = to
        sub = cur
        best = -1
        rest = avail ^ bo
        o = bo
        while o:
            b = msb[o.bit_length()]
            o ^= b
            cp = compat_get(b)
            if cp is None:
                cp = compat_of(b)
            ab = avail & cp
            if cur >= 0:
                if (b | rest) <= cur:
                    break
                if (b | ab) <= cur:
                    continue
                nxt = cur - b
                if nxt < -1:
                    nxt = -1
            else:
                nxt = -1
            r = dfs(rem ^ rmask[b], ab, nxt)
            if r >= 0:
                cand = b | r
                if cand > best:
                    best = cand
                if cand > cur:
                    cur = cand
        if best >= 0:
            memo[rem] = best
            tot = forced | best
            memo[start_rem] = tot
            return tot
        fails += 1
        memo[rem] = -(sub + 2)
        memo[start_rem] = -(start_lb + 2)
        return -1

    for _ in range(int(lines[0])):
        a_tok, b_tok = lines[pos].split()
        r_count = iget(a_tok)
        c_count = iget(b_tok)
        pos += 1
        full = (1 << c_count) - 1

        # parse rows, drop duplicates (the lowest row index wins)
        seen_clear()
        um = []
        uo = []
        ua = 0
        for i, ln in enumerate(lines[pos : pos + r_count]):
            m = sum(map(bget, ln.split()))
            if m not in seen:
                seen_add(m)
                um.append(m)
                uo.append(strs[i])
                ua |= m
        pos += r_count
        if ua != full:
            out.append("-1")
            continue

        # transpose row masks into per-column row bits with 5 swaps on one big int
        u = len(um)
        rev = um[::-1]
        if u < 64:
            rev += zeros[: 64 - u]
        x = fb(pack(*rev), "little")
        for sh, mk in STEPS:
            tt = ((x >> sh) ^ x) & mk
            x ^= tt ^ (tt << sh)
        w = unpack(x.to_bytes(256, "little"))
        cl = [w[c] | (w[c + 32] << 32) for c in range(c_count)]
        col_clear()
        col.update(zip(pow2, cl))
        cols = tuple(sorted(zip(cl, pow2), key=lambda p: p[0].bit_count()))

        all_rows = (1 << u) - 1
        rmask_clear()
        rmask.update(zip(rev_pow[64 - u :], um))

        compat_clear()
        memo_clear()
        memo[0] = 0
        fails = 0
        ans = dfs(full, all_rows, -1)
        if ans < 0:
            out.append("-1")
            continue
        chosen = []
        n = u - 1
        w = ans
        while w:
            h = w.bit_length() - 1
            chosen.append(uo[n - h])
            w ^= pow2[h]
        out.append(" ".join(chosen))
    return ("\n".join(out) + "\n").encode("ascii")


def main():
    env = posix.environ
    d = env.get(b"MAKEFUN_INPUT_DIR", b"/input")
    try:
        names = posix.listdir(d)
    except FileNotFoundError:
        import sys

        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    for name in names:
        if name.endswith(b".in"):
            fd = posix.open(d + b"/" + name, posix.O_RDONLY)
            data = posix.read(fd, 4194304)
            posix.close(fd)
            res = solve(data)
            od = env.get(b"MAKEFUN_OUTPUT_DIR", b"/output")
            ofd = posix.open(od + b"/" + name[:-3] + b".out", posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 0o644)
            n = posix.write(ofd, res)
            if n < len(res):
                mv = memoryview(res)
                while n < len(res):
                    n += posix.write(ofd, mv[n:])
            posix.close(ofd)
            posix._exit(0)


if __name__ == "__main__":
    main()
