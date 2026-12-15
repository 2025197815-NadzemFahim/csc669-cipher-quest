"""
DES (Data Encryption Standard), our own implementation.
Owner: Member 1

What the brief requires:
- Random 64-bit key, or an 8-character key from the player, shown in hex.
- 16 round subkeys from PC-1, left circular shifts and PC-2.
- Text -> 64-bit blocks with PKCS#7 padding on the last block.
- Each block: initial permutation, 16 Feistel rounds
  (expansion E, XOR with subkey, S-boxes, permutation P), final permutation.
- ECB mode for Easy and Medium, CBC with an IV for Hard.
- Decryption uses the same steps with the subkeys in reverse order.
"""

from . import des_tables as T

BLOCK_SIZE = 8  # bytes (64 bits)


def generate_key() -> bytes:
    """Return a random 8-byte (64-bit) DES key."""
    raise NotImplementedError("DES: generate_key")


def key_from_text(text: str) -> bytes:
    """Turn an 8-character key typed by the player into 8 bytes."""
    raise NotImplementedError("DES: key_from_text")


def des_subkeys(key: bytes, trace=None) -> list[int]:
    """PC-1, then 16 rounds of left shifts + PC-2. Return 16 subkeys of 48 bits."""
    raise NotImplementedError("DES: des_subkeys")


def pad(data: bytes) -> bytes:
    """PKCS#7: add N bytes of value N so the length is a multiple of 8."""
    raise NotImplementedError("DES: pad")


def unpad(data: bytes) -> bytes:
    """Remove PKCS#7 padding."""
    raise NotImplementedError("DES: unpad")


def sbox_lookup(box: int, six_bits: int) -> int:
    """Output (0-15) of S-box `box` (1-8) for a 6-bit input. Used by the mini-challenge."""
    raise NotImplementedError("DES: sbox_lookup")


def encrypt_block(block: int, subkeys: list[int], trace=None) -> int:
    """Encrypt one 64-bit block: IP, 16 Feistel rounds, FP."""
    raise NotImplementedError("DES: encrypt_block")


def decrypt_block(block: int, subkeys: list[int], trace=None) -> int:
    """Decrypt one 64-bit block: same as encrypt_block with subkeys reversed."""
    raise NotImplementedError("DES: decrypt_block")


def des_encrypt(data: bytes, key: bytes, mode: str = "ECB", iv: bytes | None = None, trace=None) -> bytes:
    """Pad, split into blocks and encrypt in ECB or CBC mode."""
    raise NotImplementedError("DES: des_encrypt")


def des_decrypt(data: bytes, key: bytes, mode: str = "ECB", iv: bytes | None = None, trace=None) -> bytes:
    """Decrypt every block in ECB or CBC mode, then remove the padding."""
    raise NotImplementedError("DES: des_decrypt")
