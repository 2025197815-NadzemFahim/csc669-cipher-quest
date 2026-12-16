"""
MD5, our own implementation.
Owner: Member 3

What the brief requires:
- A 128-bit digest shown as 32 hexadecimal characters.
- Show the padding step and the state (A, B, C, D) after each of the four rounds.
- Avalanche challenge: count how many of the 128 bits change
  when one character of the message changes.

Watch out: MD5 reads words and writes the digest in little-endian order.
"""


def pad_message(data: bytes) -> bytes:
    """Append 0x80, zeros until length % 64 == 56, then the 64-bit bit-length (little-endian)."""
    raise NotImplementedError("MD5: pad_message")


def md5_digest(data: bytes, trace=None) -> bytes:
    """Return the 16-byte digest. Append the padding and each round's A, B, C, D to trace."""
    raise NotImplementedError("MD5: md5_digest")


def md5_hex(data: bytes, trace=None) -> str:
    """Return the digest as 32 lowercase hex characters."""
    raise NotImplementedError("MD5: md5_hex")


def bits_changed(hex_a: str, hex_b: str) -> int:
    """Count the bits that differ between two hex digests (for the avalanche challenge)."""
    raise NotImplementedError("MD5: bits_changed")
