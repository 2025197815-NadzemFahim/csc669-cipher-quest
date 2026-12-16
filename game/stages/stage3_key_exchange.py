"""
Stage 3: Secure Key Exchange using RSA (Challenge 3)
Owner: Member 2

The stage must:
1. Encrypt the DES key with the public key (n, e), byte by byte when n is too small.
2. Show the encrypted DES key.
3. Ask the player for the private key d, decrypt the key with (n, d),
   and check that it matches the original DES key. Score the answer.
Step view: show c = m^e mod n for each byte. Give a hint about where d came from.

Reads:  state.des_key, state.n, state.e, state.d
Writes: state.encrypted_key
"""

from algorithms import rsa
from game import ui
from game.settings import CORRECT, WRONG


def run(state) -> None:
    raise NotImplementedError("Stage 3")
