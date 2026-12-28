"""
Difficulty levels and scoring.
Owner: Member 2

From the brief:
- Easy: small primes and a one-block message (ECB).
- Medium: larger primes and multi-block messages.
- Hard: larger primes, CBC mode with an IV, and hidden tampering.

To make the game easier or harder, change the numbers here. Nothing else needs to change.
"""

DIFFICULTIES = {
    "Easy": {
        "prime_range": (17, 97),        # n must be above 255 so each key byte can be RSA-encrypted
        "fake_factors": (3, 5, 7),      # the wrong numbers in Stage 1 divide by one of these
        "message_letters": (1, 7),      # 7 letters + PKCS#7 padding = exactly one 64-bit block
        "des_mode": "ECB",
        "time_limit": 120,              # seconds for each question (time attack)
        "deliveries": 2,                # how many packets arrive in Stage 5
        "tamper_chance": 0.5,           # a coin flip, so guessing never pays
        "hidden_tamper": False,         # part of the message turns into nonsense
    },
    "Medium": {
        "prime_range": (101, 997),
        "fake_factors": (7, 11, 13),
        "message_letters": (8, 64),     # 8 letters or more always need at least two blocks
        "des_mode": "ECB",
        "time_limit": 90,
        "deliveries": 2,
        "tamper_chance": 0.5,
        "hidden_tamper": False,
    },
    "Hard": {
        "prime_range": (1009, 9973),
        "fake_factors": (7, 11, 13, 17),
        "message_letters": (8, 128),
        "des_mode": "CBC",
        "time_limit": 60,
        "deliveries": 3,
        "tamper_chance": 0.5,
        "hidden_tamper": True,          # only one letter changes, so it still looks real
    },
}

# Points
CORRECT = 10    # a right answer
WRONG = -5      # a wrong answer, or running out of time
HINT = -2       # the first look at the hint for a question
