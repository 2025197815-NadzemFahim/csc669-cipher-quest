"""
Tests for algorithms/md5.py
Owner: Member 3

hashlib is only used here, to check our answers.
"""

import hashlib
import unittest

from algorithms import md5

MESSAGES = [
    b"",
    b"a",
    b"abc",
    b"message digest",
    b"x" * 55,   # longest message that fits one 64-byte block after padding
    b"x" * 56,   # needs a second block
    b"x" * 64,
    b"Meet at the safe house at dawn. Bring the key. " * 5,
]


class TestMD5(unittest.TestCase):
    def test_known_digest(self):
        self.assertEqual(md5.md5_hex(b""), "d41d8cd98f00b204e9800998ecf8427e")

    def test_matches_hashlib(self):
        for m in MESSAGES:
            with self.subTest(length=len(m)):
                self.assertEqual(md5.md5_hex(m), hashlib.md5(m).hexdigest())

    def test_padding(self):
        for m in MESSAGES:
            padded = md5.pad_message(m)
            self.assertEqual(len(padded) % 64, 0)
            self.assertEqual(padded[:len(m) + 1], m + b"\x80")
            self.assertEqual(int.from_bytes(padded[-8:], "little"), len(m) * 8)

    def test_bits_changed(self):
        self.assertEqual(md5.bits_changed("00" * 16, "00" * 16), 0)
        self.assertEqual(md5.bits_changed("00" * 16, "ff" * 16), 128)
        self.assertEqual(md5.bits_changed("00" * 16, "00" * 15 + "01"), 1)


if __name__ == "__main__":
    unittest.main()
