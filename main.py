import _struct
import gc
import posix

gc.disable()

_B_TOKS = b"0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64".split()
STR_TABLE = "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63".split()
POW2_64 = tuple(1 << i for i in range(64))
MSB_TABLE = (0,) + POW2_64
COL_BIT_BYTES = dict(zip(_B_TOKS[:30], POW2_64[:30]))
INT_BYTES = dict(zip(_B_TOKS, range(65)))
ZEROS_64 = [0] * 64

_ALL_2048 = (1 << 2048) - 1
_L1024 = (1 << 1024) - 1
N0 = 0xAAAAAAAA * (_ALL_2048 // ((1 << 64) - 1))
N1 = (0xCCCCCCCC * (((1 << 64) - 1) // 0xFFFFFFFF)) * (_ALL_2048 // ((1 << 128) - 1))
N2 = (0xF0F0F0F0 * (((1 << 128) - 1) // 0xFFFFFFFF)) * (_ALL_2048 // ((1 << 256) - 1))
N3 = (0xFF00FF00 * (((1 << 256) - 1) // 0xFFFFFFFF)) * (_ALL_2048 // ((1 << 512) - 1))
N4 = (0xFFFF0000 * (((1 << 512) - 1) // 0xFFFFFFFF)) * (_ALL_2048 // ((1 << 1024) - 1))
L0, L1, L2, L3, L4 = N0 & _L1024, N1 & _L1024, N2 & _L1024, N3 & _L1024, N4 & _L1024

PACK_32I = _struct.Struct("<32I").pack
UNPACK_32I = _struct.Struct("<32I").unpack
PACK_64I = _struct.Struct("<64I").pack
UNPACK_64I = _struct.Struct("<64I").unpack


def solve_bytes(data):
    lines = data.splitlines()
    if not lines:
        return b""
    bget = COL_BIT_BYTES.__getitem__
    iget = INT_BYTES.__getitem__
    str_tab = STR_TABLE
    pow2 = POW2_64
    msb = MSB_TABLE
    zeros = ZEROS_64
    p32, u32 = PACK_32I, UNPACK_32I
    p64, u64 = PACK_64I, UNPACK_64I
    l0, l1, l2, l3, l4 = L0, L1, L2, L3, L4
    n0, n1, n2, n3, n4 = N0, N1, N2, N3, N4
    from_bytes = int.from_bytes

    t_cases = int(lines[0])
    pos = 1
    out = []

    seen_masks = set()
    seen_clear = seen_masks.clear
    seen_add = seen_masks.add

    col_rows = {}
    col_rows_clear = col_rows.clear

    rmask = {}
    rmask_clear = rmask.clear

    compat = {}
    compat_clear = compat.clear
    compat_get = compat.get

    memo = {}
    memo_clear = memo.clear
    memo_get = memo.get

    all_rows = 0
    root_cols = ()
    fails = 0

    def get_compat(rb):
        conf = 0
        m = rmask[rb]
        while m:
            lsb = m & -m
            conf |= col_rows[lsb]
            m ^= lsb
        cp = all_rows ^ conf
        compat[rb] = cp
        return cp

    def dfs(start_rem, avail, start_lb):
        nonlocal fails
        if avail <= start_lb:
            return -1
        v = memo_get(start_rem)
        if v is not None:
            if v >= 0:
                return v if v > start_lb else -1
            if -v - 2 <= start_lb:
                return -1

        rem = start_rem
        u_forced = 0
        c_forced = 0
        cur_lb = start_lb

        while True:
            if cur_lb >= 0:
                if avail <= cur_lb:
                    memo[start_rem] = -(start_lb + 2)
                    return -1
                top_b = msb[avail.bit_length()]
                if cur_lb >= top_b:
                    while True:
                        c_forced |= top_b
                        rem ^= rmask[top_b]
                        cp = compat_get(top_b)
                        if cp is None:
                            cp = get_compat(top_b)
                        avail &= cp
                        cur_lb ^= top_b
                        if avail <= cur_lb:
                            memo[start_rem] = -(start_lb + 2)
                            return -1
                        top_b = msb[avail.bit_length()]
                        if cur_lb < top_b:
                            break
                    v = memo_get(rem)
                    if v is not None:
                        if v >= 0:
                            if v > cur_lb:
                                tot = u_forced | c_forced | v
                                memo[start_rem] = tot
                                return tot
                            memo[start_rem] = -(start_lb + 2)
                            return -1
                        if -v - 2 <= cur_lb:
                            memo[start_rem] = -(start_lb + 2)
                            return -1

            best_d = 65
            best_opts = 0
            prev_rem = rem
            unit_found = False

            for cb, cr in root_cols:
                if not (rem & cb):
                    continue
                opts = avail & cr
                o1 = opts & (opts - 1)
                if not o1:
                    if not opts:
                        fails += 1
                        if rem == prev_rem:
                            memo[rem] = -1
                        memo[start_rem] = -1 if c_forced == 0 else -(start_lb + 2)
                        return -1
                    if c_forced == 0:
                        u_forced |= opts
                    else:
                        c_forced |= opts
                    rem ^= rmask[opts]
                    cp = compat_get(opts)
                    if cp is None:
                        cp = get_compat(opts)
                    avail &= cp
                    if cur_lb >= 0:
                        cur_lb -= opts
                        if cur_lb < -1:
                            cur_lb = -1
                    unit_found = True
                elif best_d == 2:
                    if opts > best_opts and not (o1 & (o1 - 1)):
                        best_opts = opts
                elif not (o1 & (o1 - 1)):
                    best_d = 2
                    best_opts = opts
                else:
                    d = o1.bit_count() + 1
                    if d < best_d or (d == best_d and opts > best_opts):
                        best_d = d
                        best_opts = opts

            if not unit_found:
                break
            if not rem:
                tot = u_forced | c_forced
                if c_forced == 0:
                    memo[start_rem] = tot
                    return tot if tot > start_lb else -1
                if tot > start_lb:
                    memo[start_rem] = tot
                    return tot
                memo[start_rem] = -(start_lb + 2)
                return -1
            if avail <= cur_lb:
                memo[start_rem] = -(start_lb + 2)
                return -1
            v = memo_get(rem)
            if v is not None:
                if v >= 0:
                    tot = u_forced | c_forced | v
                    if c_forced == 0:
                        memo[start_rem] = tot
                        return tot if tot > start_lb else -1
                    if v > cur_lb:
                        memo[start_rem] = tot
                        return tot
                    memo[start_rem] = -(start_lb + 2)
                    return -1
                if -v - 2 <= cur_lb:
                    memo[start_rem] = -1 if (v == -1 and c_forced == 0) else -(start_lb + 2)
                    return -1

        if cur_lb >= 0 or fails < 12:
            k_lim = 64 if cur_lb >= 0 else 6
            top_b = msb[avail.bit_length()]
            if not (best_opts & top_b):
                tb_d = k_lim + 1
                tb_opts = 0
                m = rmask[top_b]
                while m:
                    lsb = m & -m
                    m ^= lsb
                    opts = avail & col_rows[lsb]
                    d = opts.bit_count()
                    if d < tb_d:
                        tb_d = d
                        tb_opts = opts
                if tb_opts:
                    best_opts = tb_opts

        sub_lb = cur_lb
        best = -1
        rem_avail = avail ^ best_opts
        opts = best_opts
        while opts:
            b = msb[opts.bit_length()]
            opts ^= b
            if cur_lb >= 0:
                if (b | rem_avail) <= cur_lb:
                    break
                cp = compat_get(b)
                if cp is None:
                    cp = get_compat(b)
                avail_b = avail & cp
                if (b | avail_b) <= cur_lb:
                    continue
                nxt_lb = cur_lb - b
                if nxt_lb < -1:
                    nxt_lb = -1
            else:
                cp = compat_get(b)
                if cp is None:
                    cp = get_compat(b)
                avail_b = avail & cp
                nxt_lb = -1
            sub = dfs(rem ^ rmask[b], avail_b, nxt_lb)
            if sub >= 0:
                cand = b | sub
                if cand > best:
                    best = cand
                if cand > cur_lb:
                    cur_lb = cand

        if best >= 0:
            memo[rem] = best
            tot = u_forced | c_forced | best
            memo[start_rem] = tot
            return tot

        fails += 1
        memo[rem] = -(sub_lb + 2)
        memo[start_rem] = -1 if (sub_lb == -1 and c_forced == 0) else -(start_lb + 2)
        return -1

    for _ in range(t_cases):
        a_tok, b_tok = lines[pos].split()
        r_count = iget(a_tok)
        c_count = iget(b_tok)
        pos += 1
        full_cols = (1 << c_count) - 1

        seen_clear()
        u_masks = []
        u_orig = []
        union_all = 0

        for idx in range(r_count):
            mask = sum(map(bget, lines[pos].split()))
            pos += 1
            if mask not in seen_masks:
                seen_add(mask)
                u_masks.append(mask)
                u_orig.append(str_tab[idx])
                union_all |= mask

        if union_all != full_cols:
            out.append("-1")
            continue

        u_count = len(u_masks)
        if u_count == 1:
            out.append(u_orig[0])
            continue

        col_rows_clear()
        col_list = []
        rev = u_masks[::-1]
        if u_count <= 32:
            if u_count < 32:
                rev += zeros[: 32 - u_count]
            x = from_bytes(p32(*rev), "little")
            t = ((x >> 31) ^ x) & l0
            x ^= t ^ (t << 31)
            t = ((x >> 62) ^ x) & l1
            x ^= t ^ (t << 62)
            t = ((x >> 124) ^ x) & l2
            x ^= t ^ (t << 124)
            t = ((x >> 248) ^ x) & l3
            x ^= t ^ (t << 248)
            t = ((x >> 496) ^ x) & l4
            x ^= t ^ (t << 496)
            w32 = u32(x.to_bytes(128, "little"))
            for c in range(c_count):
                cb = pow2[c]
                cr = w32[c]
                col_rows[cb] = cr
                col_list.append((cb, cr))
        else:
            if u_count < 64:
                rev += zeros[: 64 - u_count]
            x = from_bytes(p64(*rev), "little")
            t = ((x >> 31) ^ x) & n0
            x ^= t ^ (t << 31)
            t = ((x >> 62) ^ x) & n1
            x ^= t ^ (t << 62)
            t = ((x >> 124) ^ x) & n2
            x ^= t ^ (t << 124)
            t = ((x >> 248) ^ x) & n3
            x ^= t ^ (t << 248)
            t = ((x >> 496) ^ x) & n4
            x ^= t ^ (t << 496)
            w64 = u64(x.to_bytes(256, "little"))
            for c in range(c_count):
                cb = pow2[c]
                cr = w64[c] | (w64[c + 32] << 32)
                col_rows[cb] = cr
                col_list.append((cb, cr))

        col_list.sort(key=lambda kv: kv[1].bit_count())
        root_cols = tuple(col_list)

        all_rows = (1 << u_count) - 1
        rmask_clear()
        b = 1 << (u_count - 1)
        for u in range(u_count):
            rmask[b] = u_masks[u]
            b >>= 1

        compat_clear()
        memo_clear()
        memo[0] = 0
        fails = 0

        ans_w = dfs(full_cols, all_rows, -1)
        if ans_w < 0:
            out.append("-1")
            continue

        ub1 = u_count - 1
        chosen = []
        w = ans_w
        while w:
            hb = w.bit_length() - 1
            chosen.append(u_orig[ub1 - hb])
            w ^= pow2[hb]
        out.append(" ".join(chosen))

    return ("\n".join(out) + "\n").encode("ascii")


def main():
    env = posix.environ
    in_dir = env.get(b"MAKEFUN_INPUT_DIR", b"/input")
    try:
        names = posix.listdir(in_dir)
    except FileNotFoundError:
        import sys

        sys.stdout.buffer.write(solve_bytes(sys.stdin.buffer.read()))
        return

    for name in names:
        if name.endswith(b".in"):
            fd = posix.open(in_dir + b"/" + name, posix.O_RDONLY)
            chunks = []
            while True:
                buf = posix.read(fd, 4194304)
                if not buf:
                    break
                chunks.append(buf)
            posix.close(fd)
            data = chunks[0] if len(chunks) == 1 else (b"".join(chunks) if chunks else b"")
            res = solve_bytes(data)
            out_dir = env.get(b"MAKEFUN_OUTPUT_DIR", b"/output")
            ofd = posix.open(
                out_dir + b"/" + name[:-3] + b".out",
                posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC,
                0o644,
            )
            n = posix.write(ofd, res)
            if n < len(res):
                mv = memoryview(res)
                while n < len(res):
                    n += posix.write(ofd, mv[n:])
            posix.close(ofd)
            posix._exit(0)


if __name__ == "__main__":
    main()
