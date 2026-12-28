"""Offline Log8 broadcast transactions. Samples are taken after the rising edge."""

from .host import (
    Cycle,
    cmd_reset,
    decode_sum_bytes,
    dot_oracle,
    encode_sum_bytes,
    validate_byte_sequence,
)

STATUS, START, X, LOAD, SUM, COUNT, LOADED = 0, 1, 2, 3, 4, 8, 9
RELOAD = 0x80


def _shape(lanes, terms):
    if lanes not in range(1, 9) or terms not in (2, 4, 8, 16):
        raise ValueError("expected 1..8 lanes and 2/4/8/16 terms")


def encode_batch(matrices, vectors, *, overlap=True):
    """Run the same vectors on each [lane][term] matrix, starting at reset."""
    if not matrices or not matrices[0] or not vectors:
        raise ValueError("empty batch")
    return _encode(matrices, [vectors] * len(matrices), overlap)


def _encode(matrices, batches, overlap):
    lanes, terms = len(matrices[0]), len(matrices[0][0])
    _shape(lanes, terms)
    banks = []
    for matrix in matrices:
        if len(matrix) != lanes:
            raise ValueError("inconsistent lane count")
        banks.append(
            [w for row in matrix for w in validate_byte_sequence(row, "row", exact_len=terms)]
        )
    cycles = [cmd_reset()]
    offset = 0
    for m, bank in enumerate(banks):
        cycles.extend(Cycle(w, LOAD) for w in bank[offset:])
        cycles.append(Cycle(0, LOADED))
        offset = 0
        xs = [validate_byte_sequence(v, "vector", exact_len=terms) for v in batches[m]]
        for index, vector in enumerate(xs):
            cycles.append(Cycle(0, START))
            cycles.extend(Cycle(x, X) for x in vector)
            cycles.extend((Cycle(), Cycle(0, COUNT)))
            replace = overlap and index == len(xs) - 1 and m + 1 < len(banks)
            for byte in range(4 * lanes):
                read = (byte // 4 << 4) | (SUM + byte % 4)
                if replace and offset < len(bank):
                    cycles.append(Cycle(banks[m + 1][offset], RELOAD | read))
                    offset += 1
                else:
                    cycles.append(Cycle(0, read))
    return cycles


def reference(cycles, lanes=2, terms=4):
    """Predict every pin byte, computing each dot independently at completion."""
    _shape(lanes, terms)
    weights, xs, sums = [], [], []
    active = False
    outputs = []
    for c in cycles:
        op, lane = c.opcode, (c.uio_in >> 4) & 7
        data = 0
        if not c.rst_n:
            weights, xs, sums = [], [], []
            active = False
        elif not c.ena:
            outputs.append(0)
            continue
        elif op == START and not active and len(weights) == lanes * terms and not c.ui_in & 1:
            active, xs, sums = True, [], []
        elif op == X and active:
            xs.append(c.ui_in)
            if len(xs) == terms:
                active = False
                sums = [
                    dot_oracle(0, xs, weights[i : i + terms], exact_len=terms)
                    for i in range(0, len(weights), terms)
                ]
        elif not active:
            reading = SUM <= op < SUM + 4 and lane < lanes and sums
            if reading:
                data = encode_sum_bytes(sums[lane])[op - SUM]
            if op == LOAD or (reading and c.uio_in & RELOAD):
                if len(weights) == lanes * terms:
                    weights.clear()
                weights.append(c.ui_in)
        if op == STATUS:
            data = 0xB0 | (active << 3) | ((len(weights) == lanes * terms) << 1) | bool(sums)
        elif op == COUNT:
            data = len(xs)
        elif op == LOADED:
            data = len(weights)
        outputs.append(data if c.ena else 0)
    return outputs


def decode_batch(cycles, outputs, lanes=2, terms=4):
    """Check a reset-framed trace and return signed words grouped by vector."""
    values = validate_byte_sequence(outputs, "outputs", exact_len=len(cycles))
    expected = reference(cycles, lanes, terms)
    rows, pending = [], {}
    status = counted = started = ready = False
    if not cycles or cycles[0].rst_n:
        raise ValueError("need initial reset")
    for i, (c, value, want) in enumerate(zip(cycles, values, expected)):
        if value != want:
            raise ValueError(f"cycle {i} expected {want:#04x}, got {value:#04x}")
        if not c.rst_n or not c.ena:
            if not c.rst_n and i:
                raise ValueError("unexpected reset")
            continue
        op = c.opcode
        if op == LOADED:
            ready = value == lanes * terms
        elif op == LOAD:
            ready = False
        elif op == START:
            if started or not ready or c.ui_in & 1:
                raise ValueError("unfinished read or unsupported mode")
            started = True
            status = counted = False
        elif op == STATUS:
            status = value & 0xFD == 0xB1  # valid may fall during replacement
        elif op == COUNT:
            counted = value == terms
        elif SUM <= op < SUM + 4:
            lane = (c.uio_in >> 4) & 7
            if not (started and status and counted and lane < lanes):
                raise ValueError("need Log8 done, count and valid lane")
            if c.uio_in & RELOAD:
                ready = False
            pending[4 * lane + op - SUM] = value
            if len(pending) == 4 * lanes:
                rows.append(
                    tuple(
                        decode_sum_bytes([pending[4 * j + b] for b in range(4)])
                        for j in range(lanes)
                    )
                )
                pending.clear()
                started = status = counted = False
    if started or not rows:
        raise ValueError("incomplete batch")
    return rows


def encode_tiled(weights, vectors, terms=4):
    """Tile 16-term rows across resident banks, replaying the batch per tile."""
    if not weights or not vectors:
        raise ValueError("empty workload")
    _shape(len(weights), terms)
    for row in [*weights, *vectors]:
        validate_byte_sequence(row, "row", exact_len=16)
    tiles, batches = [], []
    for i in range(0, 16, terms):
        tiles.append([row[i : i + terms] for row in weights])
        batches.append([x[i : i + terms] for x in vectors])
    return _encode(tiles, batches, True)


def combine_tiles(rows, terms=4):
    """Sum tile-major readbacks in integer Q14 without rounding."""
    if not rows:
        raise ValueError("empty results")
    _shape(len(rows[0]), terms)
    size, extra = divmod(len(rows), 16 // terms)
    if extra or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("incomplete tiles")
    return [tuple(map(sum, zip(*rows[i::size]))) for i in range(size)]
