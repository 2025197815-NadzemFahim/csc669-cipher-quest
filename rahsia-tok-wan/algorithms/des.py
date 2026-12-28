"""
DES (Data Encryption Standard), our own implementation.
Owner: Member 1

How DES hides a message:
1. KEY SCHEDULE  The 64-bit key becomes 16 different 48-bit subkeys, one for each round.
2. BLOCKS        The message is padded (PKCS#7) and cut into 64-bit blocks.
3. EACH BLOCK    Initial permutation (IP), 16 Feistel rounds, final permutation (FP).
4. DECRYPTION    The same steps again, with the 16 subkeys used in reverse order.

Keys and blocks are kept as whole numbers (int), so an XOR is simply `^`.
Bit positions are counted from 1 at the left, the same way the DES standard counts them.
"""

import random

from . import des_tables as T

BLOCK_SIZE = 8  # bytes (64 bits)


# --------------------------------------------------------------- small helpers

def permute(value: int, in_bits: int, table: list[int]) -> int:
    """
    Build a new number by picking bits of `value` in the order the table lists them.

    PC-1, PC-2, IP, FP, E and P all use this one function with a different table.
    A table can shuffle bits, drop some (PC-1, PC-2) or repeat some (E).
    """
    result = 0
    for position in table:
        bit = (value >> (in_bits - position)) & 1  # position 1 is the leftmost bit
        result = (result << 1) | bit               # put the bit on the right-hand end
    return result


def rotate_left_28(half: int, amount: int) -> int:
    """Left circular shift: bits that fall off the left side come back on the right."""
    return ((half << amount) | (half >> (28 - amount))) & 0xFFFFFFF


def split_blocks(data: bytes) -> list[int]:
    """Cut the data into 64-bit blocks, each one as a whole number."""
    return [
        int.from_bytes(data[start:start + BLOCK_SIZE], "big")
        for start in range(0, len(data), BLOCK_SIZE)
    ]


# ------------------------------------------------------------------ the DES key

def generate_key() -> bytes:
    """
    Return a random 8-byte (64-bit) DES key.
    `random` is fine for a game. Real software must use a secure random source.
    """
    return random.getrandbits(64).to_bytes(BLOCK_SIZE, "big")


def key_from_text(text: str) -> bytes:
    """Turn an 8-character key typed by the player into 8 bytes."""
    key = text.encode("utf-8")
    if len(key) != BLOCK_SIZE:
        raise ValueError("A DES key needs exactly 8 characters")
    return key


def des_subkeys(key: bytes, trace=None) -> list[int]:
    """
    Key schedule: turn the 64-bit key into 16 subkeys of 48 bits.

    PC-1 drops the 8 parity bits (64 -> 56 bits) and gives two 28-bit halves, C and D.
    In every round both halves shift left by 1 or 2, then PC-2 picks 48 of the 56 bits.
    """
    if len(key) != BLOCK_SIZE:
        raise ValueError("A DES key needs exactly 8 bytes")

    key56 = permute(int.from_bytes(key, "big"), 64, T.PC1)
    c = key56 >> 28          # left half
    d = key56 & 0xFFFFFFF    # right half
    if trace is not None:
        trace.append(("Key after PC-1", f"C0 = {c:07X}   D0 = {d:07X}"))

    subkeys = []
    for number, shift in enumerate(T.SHIFTS, start=1):
        c = rotate_left_28(c, shift)
        d = rotate_left_28(d, shift)
        subkey = permute((c << 28) | d, 56, T.PC2)
        subkeys.append(subkey)
        if trace is not None:
            trace.append((f"K{number}", f"shift {shift}: C = {c:07X}   D = {d:07X}   PC-2 gives {subkey:012X}"))
    return subkeys


# --------------------------------------------------------------- PKCS#7 padding

def pad(data: bytes) -> bytes:
    """
    PKCS#7: add N bytes of value N so the length becomes a multiple of 8.
    A message that already fits still gets a whole extra block of 08s,
    so the receiver always knows there is padding to remove.
    """
    missing = BLOCK_SIZE - len(data) % BLOCK_SIZE
    return data + bytes([missing] * missing)


def unpad(data: bytes) -> bytes:
    """Remove PKCS#7 padding. Broken padding means the data was damaged or changed."""
    count = data[-1] if data else 0
    if not 1 <= count <= BLOCK_SIZE or data[-count:] != bytes([count] * count):
        raise ValueError("The padding is broken")
    return data[:-count]


# ----------------------------------------------------------------- the 16 rounds

def sbox_position(six_bits: int) -> tuple[int, int]:
    """
    Where to look in an S-box: (row, column).
    Row = the first and last bit. Column = the four bits in the middle.
    Example: 011000 -> row 00 = 0, column 1100 = 12.
    """
    row = ((six_bits >> 5) << 1) | (six_bits & 1)
    column = (six_bits >> 1) & 0b1111
    return row, column


def sbox_lookup(box: int, six_bits: int) -> int:
    """Output (0-15) of S-box `box` (1-8) for a 6-bit input. Used by the mini-challenge too."""
    row, column = sbox_position(six_bits)
    return T.SBOXES[box - 1][row][column]


def feistel(right: int, subkey: int, trace=None, label: str = "") -> int:
    """
    The f function inside every round:
    expand R from 32 to 48 bits (E), XOR with the subkey,
    squeeze it back to 32 bits with the 8 S-boxes, then shuffle with P.
    """
    expanded = permute(right, 32, T.E)
    mixed = expanded ^ subkey

    substituted = 0
    groups = []  # the 8 groups of 6 bits, kept for the step view
    for box in range(1, 9):
        six_bits = (mixed >> (48 - 6 * box)) & 0b111111
        groups.append(f"{six_bits:06b}")
        substituted = (substituted << 4) | sbox_lookup(box, six_bits)

    shuffled = permute(substituted, 32, T.P)
    if trace is not None:
        trace.append((f"{label} E(R)", f"{expanded:012X}"))
        trace.append((f"{label} XOR subkey", " ".join(groups)))
        trace.append((f"{label} S-boxes", f"{substituted:08X}"))
        trace.append((f"{label} P", f"{shuffled:08X}"))
    return shuffled


def encrypt_block(block: int, subkeys: list[int], trace=None) -> int:
    """Encrypt one 64-bit block: IP, 16 Feistel rounds, FP."""
    shuffled = permute(block, 64, T.IP)
    left = shuffled >> 32
    right = shuffled & 0xFFFFFFFF
    if trace is not None:
        trace.append(("Block in", f"{block:016X}"))
        trace.append(("After IP", f"{left:08X} | {right:08X}"))

    for number, subkey in enumerate(subkeys, start=1):
        # The old right half moves to the left unchanged.
        # The new right half is the old left half XOR f(old right half, subkey).
        left, right = right, left ^ feistel(right, subkey, trace, f"Round {number}")
        if trace is not None:
            trace.append((f"Round {number} L | R", f"{left:08X} | {right:08X}"))

    # After round 16 the halves swap places (R16, L16), then FP undoes the first shuffle.
    result = permute((right << 32) | left, 64, T.FP)
    if trace is not None:
        trace.append(("After FP", f"{result:016X}"))
    return result


def decrypt_block(block: int, subkeys: list[int], trace=None) -> int:
    """Decrypt one 64-bit block: the same rounds, with the subkeys from K16 back to K1."""
    return encrypt_block(block, subkeys[::-1], trace)


# --------------------------------------------------------------- whole messages

def check_mode(mode: str, iv: bytes | None) -> None:
    """Stop early if the mode is unknown or CBC has no proper IV."""
    if mode not in ("ECB", "CBC"):
        raise ValueError("Mode must be ECB or CBC")
    if mode == "CBC" and (iv is None or len(iv) != BLOCK_SIZE):
        raise ValueError("CBC mode needs an 8-byte IV")


def des_encrypt(data: bytes, key: bytes, mode: str = "ECB", iv: bytes | None = None, trace=None) -> bytes:
    """
    Pad the message, cut it into blocks and encrypt every block.

    ECB: each block is encrypted on its own, so equal blocks give equal ciphertext.
    CBC: each block is first XORed with the ciphertext block before it.
         The first block has nothing before it, so it uses the IV.
    The trace follows block 1 only, because every block goes through the same steps.
    """
    check_mode(mode, iv)
    subkeys = des_subkeys(key, trace)
    previous = int.from_bytes(iv, "big") if mode == "CBC" else 0

    output = b""
    for number, block in enumerate(split_blocks(pad(data)), start=1):
        block_trace = trace if number == 1 else None
        if mode == "CBC":
            block ^= previous
            if block_trace is not None:
                block_trace.append(("CBC: block 1 XOR IV", f"{block:016X}"))
        encrypted = encrypt_block(block, subkeys, block_trace)
        previous = encrypted
        output += encrypted.to_bytes(BLOCK_SIZE, "big")
    return output


def decrypt_blocks(data: bytes, key: bytes, mode: str = "ECB", iv: bytes | None = None, trace=None) -> bytes:
    """Decrypt every block but leave the padding on (useful when the padding may be broken)."""
    check_mode(mode, iv)
    if not data or len(data) % BLOCK_SIZE:
        raise ValueError("Ciphertext must be made of whole 8-byte blocks")
    subkeys = des_subkeys(key, trace)
    previous = int.from_bytes(iv, "big") if mode == "CBC" else 0

    output = b""
    for number, block in enumerate(split_blocks(data), start=1):
        plain = decrypt_block(block, subkeys, trace if number == 1 else None)
        if mode == "CBC":
            plain ^= previous   # undo the XOR that was done before encrypting
            previous = block
        output += plain.to_bytes(BLOCK_SIZE, "big")
    return output


def des_decrypt(data: bytes, key: bytes, mode: str = "ECB", iv: bytes | None = None, trace=None) -> bytes:
    """Decrypt every block in ECB or CBC mode, then remove the padding."""
    return unpad(decrypt_blocks(data, key, mode, iv, trace))
