"""
Stage 2: DES Key Generation and Encryption (Challenge 2)
Owner: Member 1

The stage must:
1. Generate a random 64-bit DES key (or let the player type 8 characters) and show it in hex.
2. Offer "View 16 subkeys? [Y/N]" and list them.
3. Ask for the message (respect the difficulty's max_message_chars).
4. Encrypt with des_mode from settings; in CBC mode create a random 8-byte IV.
5. Show the output of selected rounds [L | R] and the ciphertext in hex.
6. Mini-challenge: at least one question about a round, for example
   "What does S-box 3 output for input 101110?" Score the answer.
Step view: round outputs and a hint for the S-box question (row = outer bits, column = middle 4 bits).

Reads:  state.difficulty
Writes: state.des_key, state.iv, state.message, state.ciphertext
"""

from algorithms import des
from game import ui
from game.settings import CORRECT, DIFFICULTIES, WRONG


def run(state) -> None:
    raise NotImplementedError("Stage 2")
