"""
Tests for algorithms/des.py
Owner: Member 1

Uses the classic worked example (key 133457799BBCDFF1) and, when installed,
pycryptodome as a second opinion:  pip install -r requirements.txt
"""

import unittest

from algorithms import des

try:
    from Crypto.Cipher import DES as LibDES
    from Crypto.Util.Padding import pad as lib_pad
except ImportError:
    LibDES = None

KEY = bytes.fromhex("133457799BBCDFF1")
PLAIN = bytes.fromhex("0123456789ABCDEF")
CIPHER = bytes.fromhex("85E813540F0AB405")
K1 = int("000110110000001011101111111111000111000001110010", 2)
MESSAGES = [b"A", b"Agent X", b"exactly8", b"Meet at the safe house at dawn. Bring the key."]
IV = bytes.fromhex("0011223344556677")


class TestDES(unittest.TestCase):
    def test_first_subkey(self):
        subkeys = des.des_subkeys(KEY)
        self.assertEqual(len(subkeys), 16)
        self.assertEqual(subkeys[0], K1)

    def test_known_block(self):
        out = des.encrypt_block(int.from_bytes(PLAIN, "big"), des.des_subkeys(KEY))
        self.assertEqual(out, int.from_bytes(CIPHER, "big"))

    def test_decrypt_known_block(self):
        out = des.decrypt_block(int.from_bytes(CIPHER, "big"), des.des_subkeys(KEY))
        self.assertEqual(out, int.from_bytes(PLAIN, "big"))

    def test_padding(self):
        self.assertEqual(des.pad(b"ABC"), b"ABC" + bytes([5] * 5))
        self.assertEqual(len(des.pad(b"exactly8")), 16)
        for m in MESSAGES:
            self.assertEqual(des.unpad(des.pad(m)), m)

    def test_round_trip(self):
        for mode, iv in (("ECB", None), ("CBC", IV)):
            for m in MESSAGES:
                with self.subTest(mode=mode, message=m):
                    c = des.des_encrypt(m, KEY, mode, iv)
                    self.assertEqual(des.des_decrypt(c, KEY, mode, iv), m)

    @unittest.skipUnless(LibDES, "pycryptodome not installed")
    def test_matches_library(self):
        for m in MESSAGES:
            ecb = LibDES.new(KEY, LibDES.MODE_ECB).encrypt(lib_pad(m, 8))
            cbc = LibDES.new(KEY, LibDES.MODE_CBC, iv=IV).encrypt(lib_pad(m, 8))
            self.assertEqual(des.des_encrypt(m, KEY, "ECB"), ecb)
            self.assertEqual(des.des_encrypt(m, KEY, "CBC", IV), cbc)


if __name__ == "__main__":
    unittest.main()
