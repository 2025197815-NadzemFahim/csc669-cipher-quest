"""
Our own implementations of DES, RSA and MD5.

Rules for every file in this folder:
- Do NOT import a crypto library here (no hashlib, no pycryptodome).
  Libraries are only allowed in tests/ to check our answers.
- Comment each step clearly: the report is marked on these comments.

The `trace` convention (used by the game's step view):
- Functions that accept `trace=None` may be given a list.
- When it is a list, append (label, value) pairs for each intermediate step,
  for example: trace.append(("Round 1 L|R", "0xF0AAF0AA 0xEF4A6544")).
- When it is None, skip the extra work. The result must be the same either way.
"""
