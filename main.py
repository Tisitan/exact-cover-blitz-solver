import posix


def solve(data):
    # Row 0 is the highest bit. No two covers are strict subsets, so the
    # first differing bit decides their lexicographic order exactly.
    bits = [0] + [1 << i for i in range(64)]
    labels = [str(i).encode() for i in range(65)]
    numbers = dict(zip(labels, range(65)))
    # Two spaces encode a line break as an empty token. The rules guarantee
    # one space between numbers and no leading or trailing spaces.
    numbers[b""] = 255
    lines = bytes(map(numbers.get, data.replace(b"\n", b"  ").split(b" "))).split(b"\xff")
    powers = bits[1:]
    pos = 1
    out = []

    def row_info(i):
        # i is the bit length of the row's bit. Build conflicts on first use.
        forbidden = mask = 0
        for j in raw[i - 1]:
            forbidden |= col[j]
            mask |= powers[j]
        info[i] = pair = mask, all_rows ^ forbidden
        return pair

    def search(left, free, used):
        nonlocal best
        if best and used | free <= best:
            return
        # A completion depends only on the uncovered columns. If it uses a
        # row excluded on the stronger path, that sibling was searched first.
        if seen.get(left, -1) >= used:
            return
        seen[left] = used
        # Try the earliest rows before paying for a full column scan.
        if free and len(seen) < 3:
            i = free.bit_length()
            b = bits[i]
            mask, ok = info[i] or row_info(i)
            search(left ^ mask, free & ok, used | b)
            free ^= b
            if used | free <= best:
                return

        while left:
            if not free:
                return
            degree = 65
            branch = 0
            for bit, rows in columns:
                if left & bit:
                    options = rows & free
                    count = options.bit_count()
                    if count < degree:
                        if count > 1:
                            degree = count
                            branch = options
                        elif count:
                            i = options.bit_length()
                            used |= options
                            mask, ok = info[i] or row_info(i)
                            left ^= mask
                            free &= ok
                            if not free:
                                break
                        else:
                            return
            # A forced pick can invalidate an earlier column's options.
            # Reuse the pivot only if all of its rows are still available.
            if branch and branch & free == branch:
                break
        else:
            if used > best:
                best = used
            return

        # Every completion needs one row from branch. We can also try the
        # earliest free row first, then exclude it from all later siblings.
        if best or len(seen) < 9:
            branch |= bits[free.bit_length()]
        while branch and (not best or used | free > best):
            i = branch.bit_length()
            b = bits[i]
            mask, ok = info[i] or row_info(i)
            search(left ^ mask, free & ok, used | b)
            branch ^= b
            free ^= b

    for _ in range(lines[0][0]):
        n, c = lines[pos]
        raw = lines[pos + n : pos : -1]
        pos += n + 1
        width = len(raw[-1])
        if width == c:
            out.append(b"0")
            continue
        best = 0
        if width == 1 and sum(map(len, raw)) == n:
            # Reversed input makes the earliest duplicate win for each cell.
            first = dict(zip(raw, powers))
            if len(first) == c:
                best = sum(first.values())
        elif c % width and len(raw[0]) == width and len(set(map(len, raw))) == 1:
            # Equal-size rows can only cover a multiple of their size.
            out.append(b"-1")
            continue
        else:
            col = [0] * c
            for b, row in zip(powers, raw):
                for j in row:
                    col[j] |= b
            columns = list(zip(powers, col))
            all_rows = (1 << n) - 1
            info = [None] * 65
            seen = {}
            search((1 << c) - 1, all_rows, 0)
        answer = []
        while best:
            i = best.bit_length()
            answer.append(labels[n - i])
            best ^= bits[i]
        out.append(b" ".join(answer) or b"-1")
    return b"\n".join(out) + b"\n"


if __name__ == "__main__":
    env = posix.environ
    folder = env.get(b"MAKEFUN_INPUT_DIR", b"/input")
    try:
        name = posix.listdir(folder)[0]
    except FileNotFoundError:
        import sys
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
    else:
        with open(folder + b"/" + name, "rb") as source:
            result = solve(source.read())
        dest = env.get(b"MAKEFUN_OUTPUT_DIR", b"/output") + b"/" + name[:-3] + b".out"
        with open(dest, "wb") as output:
            output.write(result)
        posix._exit(0)
