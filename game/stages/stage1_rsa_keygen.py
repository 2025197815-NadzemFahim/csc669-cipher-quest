"""
Stage 1: RSA Key Generation (Challenge 1)
Owner: Member 2

The stage must:
1. Generate random p and q in the difficulty's prime_range and ask
   "Are they prime? [Y/N]". Score the answer; re-roll until both are prime.
2. Compute and show n = p * q and phi(n) = (p - 1)(q - 1).
3. Offer a list of e values with gcd(e, phi) = 1 and let the player choose one.
4. Compute d with the Extended Euclidean Algorithm.
5. Show the public key (n, e) and the private key (n, d).
Step view: show the working for n, phi and d. Give a hint for each question.

Reads:  state.difficulty
Writes: state.p, state.q, state.n, state.phi, state.e, state.d
"""

from algorithms import rsa
from game import ui
from game.settings import CORRECT, DIFFICULTIES, WRONG


def run(state) -> None:
    raise NotImplementedError("Stage 1")
