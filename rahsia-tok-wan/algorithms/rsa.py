"""
RSA, our own implementation.
Owner: Member 2

How RSA makes and uses keys:
1. PRIMES       Pick two different primes, p and q.
2. MODULUS      n = p * q, and phi(n) = (p - 1) * (q - 1).
3. PUBLIC KEY   Pick e with gcd(e, phi(n)) = 1. The public key is (n, e).
4. PRIVATE KEY  d is the inverse of e: (e * d) mod phi(n) = 1. The private key is (n, d).
5. USE          Lock with c = m^e mod n. Open with m = c^d mod n.

In the game, RSA locks the 8 bytes of the DES key. Our n is too small to hold the whole
64-bit key in one go, so each byte is locked on its own.
"""

import random


# ---------------------------------------------------------------------- primes

def smallest_factor(n: int) -> int:
    """
    Return the smallest number above 1 that divides n.
    It is enough to try up to the square root of n: if n = a * b, then one of
    a and b is not bigger than that. If nothing divides n, the answer is n itself.
    """
    divisor = 2
    while divisor * divisor <= n:
        if n % divisor == 0:
            return divisor
        divisor += 1
    return n


def is_prime(n: int) -> bool:
    """A prime is above 1 and only 1 and itself divide it."""
    return n > 1 and smallest_factor(n) == n


def random_prime(low: int, high: int) -> int:
    """Return a random prime between low and high (inclusive)."""
    while True:
        number = random.randint(low, high)
        if is_prime(number):
            return number


# -------------------------------------------------------------- gcd and inverse

def gcd(a: int, b: int) -> int:
    """Greatest common divisor (Euclidean algorithm): keep replacing (a, b) with (b, a mod b)."""
    while b != 0:
        a, b = b, a % b
    return a


def valid_exponents(phi: int, count: int = 5) -> list[int]:
    """Return up to `count` values of e with 1 < e < phi and gcd(e, phi) == 1."""
    found = []
    for e in range(2, phi):
        if gcd(e, phi) == 1:
            found.append(e)
            if len(found) == count:
                break
    return found


def extended_gcd(a: int, b: int, trace=None) -> tuple[int, int, int]:
    """
    Extended Euclidean Algorithm: return (g, x, y) such that a*x + b*y = g = gcd(a, b).
    It is the normal gcd, but it also remembers how every remainder was made from a and b.
    """
    old_r, r = a, b
    old_x, x = 1, 0   # old_r = a*old_x + b*old_y is true at every step
    old_y, y = 0, 1
    while r != 0:
        quotient = old_r // r
        if trace is not None:
            trace.append(("Euclid step", f"{old_r} = {quotient} x {r} + {old_r - quotient * r}"))
        old_r, r = r, old_r - quotient * r
        old_x, x = x, old_x - quotient * x
        old_y, y = y, old_y - quotient * y
    return old_r, old_x, old_y


def mod_inverse(e: int, phi: int, trace=None) -> int:
    """
    Return d such that (e * d) % phi == 1.
    extended_gcd gives phi*x + e*y = 1, so e*y leaves remainder 1: y is the inverse of e.
    y can be negative, and `% phi` brings it back between 0 and phi.
    """
    g, _, y = extended_gcd(phi, e, trace)
    if g != 1:
        raise ValueError(f"{e} has no inverse, because gcd({e}, {phi}) = {g}")
    d = y % phi
    if trace is not None:
        trace.append(("Inverse of e", f"d = {y} mod {phi} = {d}"))
        trace.append(("Check", f"{e} x {d} mod {phi} = {(e * d) % phi}"))
    return d


# ------------------------------------------------------------------ keys and use

def mod_pow(base: int, exp: int, mod: int) -> int:
    """
    Compute (base ** exp) % mod with square-and-multiply.
    Read the exponent in binary from the right. Square the base for every bit,
    and multiply it into the result only where the bit is 1.
    This needs about 24 steps for a 7-digit exponent instead of millions.
    """
    result = 1 % mod
    base %= mod
    while exp > 0:
        if exp & 1:                       # this bit is 1: use the current power
            result = (result * base) % mod
        base = (base * base) % mod        # next power: base^2, base^4, base^8, ...
        exp >>= 1                         # move to the next bit
    return result


def generate_keypair(p: int, q: int, e: int, trace=None) -> tuple[int, int, int]:
    """Return (n, e, d) for the chosen primes and exponent."""
    n = p * q
    phi = (p - 1) * (q - 1)
    if trace is not None:
        trace.append(("Modulus", f"n = {p} x {q} = {n}"))
        trace.append(("phi(n)", f"({p} - 1) x ({q} - 1) = {phi}"))
        trace.append(("Public exponent", f"e = {e}, and gcd({e}, {phi}) = {gcd(e, phi)}"))
    d = mod_inverse(e, phi, trace)
    return n, e, d


def rsa_encrypt_bytes(data: bytes, n: int, e: int, trace=None) -> list[int]:
    """Lock each byte on its own with the public key: c = m^e mod n. Needs n > 255."""
    if n <= 255:
        raise ValueError("n must be above 255 to hold any byte")
    blocks = []
    for m in data:
        c = mod_pow(m, e, n)
        blocks.append(c)
        if trace is not None:
            trace.append((f"Byte {m:02X}", f"{m}^{e} mod {n} = {c}"))
    return blocks


def rsa_decrypt_bytes(blocks: list[int], n: int, d: int, trace=None) -> bytes:
    """
    Open each number with the private key: m = c^d mod n.
    With the wrong d the answers are usually too big to be bytes, which raises ValueError.
    """
    values = []
    for c in blocks:
        m = mod_pow(c, d, n)
        values.append(m)
        if trace is not None:
            shown = f"{m} = {m:02X}" if m <= 255 else f"{m}, which is not a byte"
            trace.append((f"Number {c}", f"{c}^{d} mod {n} = {shown}"))
    if max(values, default=0) > 255:
        raise ValueError("This private key does not open the lock")
    return bytes(values)
