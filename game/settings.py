"""
Difficulty levels and scoring.
Owner: Member 2

From the brief:
- Easy: small primes and a one-block message (ECB).
- Medium: larger primes and multi-block messages.
- Hard: larger primes, CBC mode with an IV, and hidden tampering.

These numbers are starting suggestions: tune them after playing.
"""

DIFFICULTIES = {
    "Easy": {
        "prime_range": (17, 97),     # n must be above 255 so each key byte can be RSA-encrypted
        "max_message_chars": 7,      # 7 bytes + PKCS#7 padding = exactly one 64-bit block
        "des_mode": "ECB",
        "time_limit": 120,           # seconds per challenge (time attack)
        "tamper_chance": 0.3,        # chance that Stage 5 secretly changes the packet
        "hidden_tamper": False,      # Easy/Medium: the tampering is easy to spot
    },
    "Medium": {
        "prime_range": (101, 997),
        "max_message_chars": 64,
        "des_mode": "ECB",
        "time_limit": 90,
        "tamper_chance": 0.4,
        "hidden_tamper": False,
    },
    "Hard": {
        "prime_range": (1009, 9973),
        "max_message_chars": 128,
        "des_mode": "CBC",
        "time_limit": 60,
        "tamper_chance": 0.5,
        "hidden_tamper": True,
    },
}

# Points for each challenge answer
CORRECT = 10
WRONG = -5
