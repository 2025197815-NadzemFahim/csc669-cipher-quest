"""
DES constant tables.
Owner: Member 1

Copy each table from the DES standard (FIPS 46-3) or the lecture notes.
Values are 1-based bit positions, exactly as printed in the standard.
Check every table carefully: one wrong number breaks the whole cipher.
"""

# Key schedule
PC1: list[int] = []        # 56 entries: 64-bit key -> 56 bits (drops parity bits)
PC2: list[int] = []        # 48 entries: 56 bits -> 48-bit round subkey
SHIFTS: list[int] = []     # 16 entries: left circular shift amount per round

# Data path
IP: list[int] = []         # 64 entries: initial permutation
FP: list[int] = []         # 64 entries: final permutation (inverse of IP)
E: list[int] = []          # 48 entries: expansion of the 32-bit right half
P: list[int] = []          # 32 entries: permutation after the S-boxes

# 8 S-boxes, each 4 rows x 16 columns of values 0-15
SBOXES: list[list[list[int]]] = []
