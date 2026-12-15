"""
Stage 5: Decryption and Integrity Verification (Challenge 5)
Owner: Member 3

The stage must:
1. Hand the packet back to the player. Using tamper_chance from settings,
   sometimes secretly change the ciphertext or the digest first
   (in Hard, hidden_tamper is True: make the change subtle).
2. Decrypt the DES key with RSA (n, d), then decrypt the ciphertext with DES
   (subkeys in reverse; CBC needs the IV from the packet).
3. Compute the MD5 digest of the decrypted message and show both digests.
4. Ask "Is this message AUTHENTIC or TAMPERED?"
   Correct answer earns points, wrong answer loses points.
Step view: show each step of the receiver's work and a hint about comparing digests.

Reads:  state.packet, state.n, state.d, state.difficulty
Writes: nothing new (only the score)
"""

import random

from algorithms import des, md5, rsa
from game import ui
from game.settings import CORRECT, DIFFICULTIES, WRONG


def run(state) -> None:
    raise NotImplementedError("Stage 5")
