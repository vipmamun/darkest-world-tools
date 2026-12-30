"""QR Code encoder written from scratch — pure stdlib, no dependencies.

Byte mode, error-correction level M, versions 1-10 (up to 213 bytes),
fixed mask pattern 0. Renders to terminal text, SVG, or PBM image.
"""

# version -> (ec_codewords_per_block, [(num_blocks, data_codewords_per_block), ...])
_EC_TABLE_M = {
    1: (10, [(1, 16)]),
    2: (16, [(1, 28)]),
    3: (26, [(1, 44)]),
    4: (18, [(2, 32)]),
    5: (24, [(2, 43)]),
    6: (16, [(4, 27)]),
    7: (18, [(4, 31)]),
    8: (22, [(2, 38), (2, 39)]),
    9: (22, [(3, 36), (2, 37)]),
    10: (26, [(4, 43), (1, 44)]),
}
_ALIGNMENT = {
    1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30],
    6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46],
    10: [6, 28, 50],
}
_REMAINDER_BITS = {1: 0, 2: 7, 3: 7, 4: 7, 5: 7, 6: 7, 7: 0, 8: 0, 9: 0, 10: 0}

# --------------------------------------------------------------- GF(256)
_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    return 0 if a == 0 or b == 0 else _EXP[_LOG[a] + _LOG[b]]


def _rs_generator(degree: int) -> list:
    poly = [1]
    for i in range(degree):
        poly = _poly_mul(poly, [1, _EXP[i]])
    return poly


def _poly_mul(p: list, q: list) -> list:
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] ^= _gf_mul(a, b)
    return out


def _rs_remainder(data: list, ec_len: int) -> list:
    gen = _rs_generator(ec_len)
    result = [0] * ec_len
    for byte in data:
        factor = byte ^ result.pop(0)
        result.append(0)
        for i in range(ec_len):
            result[i] ^= _gf_mul(gen[i + 1], factor)
    return result


# --------------------------------------------------------------- encoding
def _data_capacity(version: int) -> int:
    return sum(count * size for count, size in _EC_TABLE_M[version][1])


def _choose_version(num_bytes: int) -> int:
    for version in range(1, 11):
        count_bits = 8 if version <= 9 else 16
        if 4 + count_bits + num_bytes * 8 <= _data_capacity(version) * 8:
            return version
    raise ValueError("text too long for QR version 10-M (max 213 bytes)")


def _data_codewords(data: bytes, version: int) -> list:
    capacity_bits = _data_capacity(version) * 8
    bits = []

    def push(value: int, length: int) -> None:
        for i in range(length - 1, -1, -1):
            bits.append((value >> i) & 1)

    push(0b0100, 4)                                   # byte mode
    push(len(data), 8 if version <= 9 else 16)        # character count
    for byte in data:
        push(byte, 8)
    push(0, min(4, capacity_bits - len(bits)))        # terminator
    while len(bits) % 8:
        bits.append(0)
    pad = [0xEC, 0x11]
    i = 0
    while len(bits) < capacity_bits:
        push(pad[i % 2], 8)
        i += 1
    return [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]


def _interleave(data_codewords: list, version: int) -> list:
    ec_len, groups = _EC_TABLE_M[version]
    blocks, pos = [], 0
    for count, size in groups:
        for _ in range(count):
            block = data_codewords[pos:pos + size]
            pos += size
            blocks.append((block, _rs_remainder(block, ec_len)))
    out = []
    for i in range(max(len(b[0]) for b in blocks)):
        for data_block, _ in blocks:
            if i < len(data_block):
                out.append(data_block[i])
    for i in range(ec_len):
        for _, ec_block in blocks:
            out.append(ec_block[i])
    return out


def _format_bits() -> int:
    """15-bit format information for EC level M (00) + mask 0 (000)."""
    data = 0b00000
    rem = data
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    return ((data << 10) | rem) ^ 0x5412


def _version_bits(version: int) -> int:
    rem = version
    for _ in range(12):
        rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
    return (version << 12) | rem


def encode(text: str) -> list:
    """Encode text -> matrix of rows, each a list of bool (True = dark)."""
    data = text.encode("utf-8")
    if not data:
        raise ValueError("cannot encode empty text")
    version = _choose_version(len(data))
    codewords = _interleave(_data_codewords(data, version), version)
    bits = []
    for cw in codewords:
        bits.extend((cw >> i) & 1 for i in range(7, -1, -1))
    bits.extend([0] * _REMAINDER_BITS[version])

    size = 17 + 4 * version
    matrix = [[None] * size for _ in range(size)]  # matrix[y][x]

    def set_cell(x, y, value):
        matrix[y][x] = bool(value)

    def finder(cx, cy):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < size and 0 <= y < size:
                    dist = max(abs(dx), abs(dy))
                    set_cell(x, y, dist != 2 and dist != 4)

    finder(3, 3)
    finder(size - 4, 3)
    finder(3, size - 4)

    for i in range(size):  # timing patterns
        if matrix[6][i] is None:
            set_cell(i, 6, i % 2 == 0)
        if matrix[i][6] is None:
            set_cell(6, i, i % 2 == 0)

    centers = _ALIGNMENT[version]
    for cy in centers:
        for cx in centers:
            # skip only the three combos that overlap finder patterns;
            # patterns centred on the timing lines are still placed
            if (cx, cy) in ((centers[0], centers[0]),
                            (centers[0], centers[-1]),
                            (centers[-1], centers[0])):
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    set_cell(cx + dx, cy + dy, max(abs(dx), abs(dy)) != 1)

    # reserve format-information cells (filled in after masking)
    for i in range(9):
        if matrix[8][i] is None:
            matrix[8][i] = False
        if matrix[i][8] is None:
            matrix[i][8] = False
    for i in range(8):
        if matrix[8][size - 1 - i] is None:
            matrix[8][size - 1 - i] = False
        if matrix[size - 1 - i][8] is None:
            matrix[size - 1 - i][8] = False

    if version >= 7:  # reserve version-information areas
        for i in range(18):
            matrix[i // 3][size - 11 + i % 3] = False
            matrix[size - 11 + i % 3][i // 3] = False

    # place data bits in the standard upward zigzag, applying mask 0
    bit_index = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for y in rows:
            for x in (col, col - 1):
                if matrix[y][x] is None:
                    bit = bits[bit_index] if bit_index < len(bits) else 0
                    bit_index += 1
                    if (x + y) % 2 == 0:  # mask pattern 0
                        bit ^= 1
                    matrix[y][x] = bool(bit)
        upward = not upward
        col -= 2

    # format information (both copies) + dark module
    fmt = _format_bits()

    def fmt_bit(i):
        return (fmt >> i) & 1

    for i in range(6):
        set_cell(8, i, fmt_bit(i))
    set_cell(8, 7, fmt_bit(6))
    set_cell(8, 8, fmt_bit(7))
    set_cell(7, 8, fmt_bit(8))
    for i in range(9, 15):
        set_cell(14 - i, 8, fmt_bit(i))
    for i in range(8):
        set_cell(size - 1 - i, 8, fmt_bit(i))
    for i in range(8, 15):
        set_cell(8, size - 15 + i, fmt_bit(i))
    set_cell(8, size - 8, 1)

    if version >= 7:
        vbits = _version_bits(version)
        for i in range(18):
            bit = (vbits >> i) & 1
            set_cell(size - 11 + i % 3, i // 3, bit)
            set_cell(i // 3, size - 11 + i % 3, bit)

    return matrix


# --------------------------------------------------------------- rendering
def to_terminal(matrix: list, border: int = 2) -> str:
    """Compact half-block rendering that fits a phone screen in Termux."""
    size = len(matrix)
    padded = [[False] * (size + 2 * border) for _ in range(border)]
    for row in matrix:
        padded.append([False] * border + list(row) + [False] * border)
    padded += [[False] * (size + 2 * border) for _ in range(border)]
    if len(padded) % 2:
        padded.append([False] * (size + 2 * border))
    lines = []
    for y in range(0, len(padded), 2):
        line = ""
        for x in range(len(padded[0])):
            top, bottom = padded[y][x], padded[y + 1][x]
            line += "█" if top and bottom else "▀" if top else "▄" if bottom else " "
        lines.append(line.rstrip())
    return "\n".join(lines)


def to_svg(matrix: list, border: int = 4, scale: int = 10) -> str:
    size = len(matrix) + 2 * border
    rects = "".join(
        f'<rect x="{(x + border) * scale}" y="{(y + border) * scale}" '
        f'width="{scale}" height="{scale}"/>'
        for y, row in enumerate(matrix) for x, cell in enumerate(row) if cell
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size * scale}" '
        f'height="{size * scale}"><rect width="100%" height="100%" fill="#fff"/>'
        f'<g fill="#000">{rects}</g></svg>'
    )


def save_pbm(matrix: list, path: str, border: int = 4, scale: int = 8) -> str:
    """Save as a binary PBM image (openable by most image viewers)."""
    size = (len(matrix) + 2 * border) * scale
    with open(path, "wb") as fh:
        fh.write(f"P4\n{size} {size}\n".encode())
        for y in range(size):
            row_bits = []
            for x in range(size):
                mx, my = x // scale - border, y // scale - border
                dark = 0 <= mx < len(matrix) and 0 <= my < len(matrix) and matrix[my][mx]
                row_bits.append(1 if dark else 0)
            for i in range(0, size, 8):
                byte = 0
                for bit in row_bits[i:i + 8]:
                    byte = (byte << 1) | bit
                byte <<= 8 - len(row_bits[i:i + 8])
                fh.write(bytes([byte]))
    return path
