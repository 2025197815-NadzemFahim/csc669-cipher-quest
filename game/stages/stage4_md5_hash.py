"""
Stage 4: Message Hashing using MD5 (Challenge 4)
Owner: Member 3

The stage must:
1. Compute the MD5 digest (32 hex characters) of the original message.
2. Show the padding step and the state after each of the four rounds.
3. Avalanche challenge: the player changes one character, the game shows the
   new digest and how many of the 128 bits changed.
4. Build the packet: DES ciphertext + RSA-encrypted DES key + MD5 digest.
Step view: the padded message in hex and A, B, C, D after each round.

Reads:  state.message, state.ciphertext, state.encrypted_key, state.iv
Writes: state.digest, state.packet
"""

from algorithms import md5
from game import ui
from game.settings import CORRECT, WRONG


def run(state) -> None:
    raise NotImplementedError("Stage 4")
