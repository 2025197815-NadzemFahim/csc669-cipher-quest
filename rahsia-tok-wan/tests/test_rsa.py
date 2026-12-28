"""
Tests for algorithms/rsa.py
Owner: Member 2

Uses the textbook example p = 61, q = 53, e = 17, which gives n = 3233 and d = 2753.
Python's built-in pow() is only used here, to check mod_pow.
"""

import random
import unittest

from algorithms import rsa

PRIMES_UNDER_100 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
                    53, 59, 61, 67, 71, 73, 79, 83, 89, 97]


class TestRSA(unittest.TestCase):
    def test_is_prime(self):
        for n in range(100):
            self.assertEqual(rsa.is_prime(n), n in PRIMES_UNDER_100, n)

    def test_random_prime(self):
        for _ in range(20):
            p = rsa.random_prime(100, 1000)
            self.assertTrue(100 <= p <= 1000)
            self.assertTrue(rsa.is_prime(p))

    def test_gcd(self):
        self.assertEqual(rsa.gcd(3120, 17), 1)
        self.assertEqual(rsa.gcd(48, 18), 6)

    def test_valid_exponents(self):
        phi = 3120
        es = rsa.valid_exponents(phi)
        self.assertTrue(es)
        for e in es:
            self.assertTrue(1 < e < phi)
            self.assertEqual(rsa.gcd(e, phi), 1)

    def test_mod_inverse(self):
        self.assertEqual(rsa.mod_inverse(17, 3120), 2753)

    def test_mod_pow(self):
        for _ in range(50):
            b, e, m = random.randint(0, 10**6), random.randint(0, 10**4), random.randint(2, 10**6)
            self.assertEqual(rsa.mod_pow(b, e, m), pow(b, e, m))

    def test_keypair(self):
        self.assertEqual(rsa.generate_keypair(61, 53, 17), (3233, 17, 2753))

    def test_wrong_private_key(self):
        """A wrong d must never give the right key back."""
        des_key = bytes.fromhex("133457799BBCDFF1")
        blocks = rsa.rsa_encrypt_bytes(des_key, 3233, 17)
        for wrong in (1, 7, 2752, 2754):
            try:
                self.assertNotEqual(rsa.rsa_decrypt_bytes(blocks, 3233, wrong), des_key)
            except ValueError:
                pass  # the numbers were too big to be bytes, which is also a "no"

    def test_no_inverse(self):
        with self.assertRaises(ValueError):
            rsa.mod_inverse(12, 3120)

    def test_key_round_trip(self):
        des_key = bytes.fromhex("133457799BBCDFF1")
        blocks = rsa.rsa_encrypt_bytes(des_key, 3233, 17)
        self.assertEqual(len(blocks), 8)
        self.assertEqual(rsa.rsa_decrypt_bytes(blocks, 3233, 2753), des_key)


if __name__ == "__main__":
    unittest.main()
