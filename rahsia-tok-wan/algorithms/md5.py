"""
MD5, our own implementation.
Owner: Member 3

How MD5 makes a 128-bit fingerprint of any message:
1. PADDING  Add the byte 80, then zeros, then the message length, to fill whole 64-byte chunks.
2. START    Four 32-bit numbers A, B, C and D begin with fixed values.
3. ROUNDS   Every chunk goes through 4 rounds of 16 steps that mix it into A, B, C and D.
4. ADD      The result is added to the A, B, C and D from before the chunk.
5. DIGEST   A, B, C and D are joined into 16 bytes, shown as 32 hex characters.

MD5 is little-endian: words are read and written with the smallest byte first.
"""

import math

CHUNK_SIZE = 64      # bytes (512 bits)
MASK = 0xFFFFFFFF    # keeps a number inside 32 bits

# The fixed starting values of A, B, C and D.
START = (0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476)

# How far each of the 64 steps rotates left: 4 amounts per round, used 4 times.
SHIFTS = [7, 12, 17, 22] * 4 + [5, 9, 14, 20] * 4 + [4, 11, 16, 23] * 4 + [6, 10, 15, 21] * 4

# One constant for each step, made from the sine of 1, 2, 3, ... 64.
K = [int(abs(math.sin(step + 1)) * 2**32) & MASK for step in range(64)]


def pad_message(data: bytes) -> bytes:
    """
    Append 0x80, then zeros until 8 bytes are left in the chunk,
    then the message length in bits as a 64-bit little-endian number.
    """
    padded = data + b"\x80"
    while len(padded) % CHUNK_SIZE != 56:
        padded += b"\x00"
    return padded + (len(data) * 8).to_bytes(8, "little")


def rotate_left_32(value: int, amount: int) -> int:
    """Left circular shift of a 32-bit number."""
    return ((value << amount) | (value >> (32 - amount))) & MASK


def mix(step: int, b: int, c: int, d: int) -> tuple[int, int]:
    """
    The mixing function changes in every round, and so does the order of the message words.
    Return (mixed bits, which of the 16 message words to use).
    """
    if step < 16:                                   # round 1
        return (b & c) | (~b & d), step
    if step < 32:                                   # round 2
        return (d & b) | (~d & c), (5 * step + 1) % 16
    if step < 48:                                   # round 3
        return b ^ c ^ d, (3 * step + 5) % 16
    return c ^ (b | (~d & MASK)), (7 * step) % 16   # round 4


def process_chunk(chunk: bytes, state: tuple, trace=None, label: str = "") -> tuple:
    """Run one 64-byte chunk through the 4 rounds and return the new (A, B, C, D)."""
    # Cut the chunk into sixteen 32-bit words.
    words = [int.from_bytes(chunk[i:i + 4], "little") for i in range(0, CHUNK_SIZE, 4)]
    a, b, c, d = state

    for step in range(64):
        mixed, word = mix(step, b, c, d)
        total = (a + mixed + K[step] + words[word]) & MASK
        # Everything moves one place along, and B gets the newly mixed value.
        a, d, c, b = d, c, b, (b + rotate_left_32(total, SHIFTS[step])) & MASK

        if trace is not None and step % 16 == 15:   # the end of a round
            trace.append((f"{label} after round {step // 16 + 1}", f"{a:08x} {b:08x} {c:08x} {d:08x}"))

    # Add the values from before this chunk, so the chunk cannot simply be undone.
    return tuple((old + new) & MASK for old, new in zip(state, (a, b, c, d)))


def md5_digest(data: bytes, trace=None) -> bytes:
    """Return the 16-byte digest. The padding and each round's A, B, C, D go into the trace."""
    padded = pad_message(data)
    if trace is not None:
        zeros = len(padded) - len(data) - 9
        trace.append(("Padding", f"{len(data)} bytes + 80 + {zeros} zero bytes + 8 length bytes = {len(padded)} bytes"))
        trace.append(("Padded message", padded.hex(" ")))

    state = START
    for number, start in enumerate(range(0, len(padded), CHUNK_SIZE), start=1):
        state = process_chunk(padded[start:start + CHUNK_SIZE], state, trace, f"Chunk {number}")
        if trace is not None:
            trace.append((f"Chunk {number} added", " ".join(f"{value:08x}" for value in state)))

    return b"".join(value.to_bytes(4, "little") for value in state)


def md5_hex(data: bytes, trace=None) -> str:
    """Return the digest as 32 lowercase hex characters."""
    return md5_digest(data, trace).hex()


def bits_changed(hex_a: str, hex_b: str) -> int:
    """
    Count the bits that differ between two hex digests (for the avalanche challenge).
    XOR leaves a 1 wherever the two digests are different, so we count the 1s.
    """
    return bin(int(hex_a, 16) ^ int(hex_b, 16)).count("1")
