"""
Stage 1: RSA Key Generation (Challenge 1)
Owner: Member 2

The player makes the receiver's lock:
1. Six random numbers appear. The player picks two, and the game checks they are prime.
2. The game computes n = p * q and phi(n) = (p - 1)(q - 1).
3. The player picks e from four values. Only one has gcd(e, phi(n)) = 1.
4. The game computes d with the Extended Euclidean Algorithm.
5. The public key (n, e) and the private key (n, d) are shown.

Reads:  state.level
Writes: state.p, state.q, state.n, state.phi, state.e, state.d
"""

import random
from functools import partial

from algorithms import rsa
from game import ui
from game.screen import StageScreen


def number_tray(low: int, high: int, fake_factors: tuple) -> list[int]:
    """Six different random numbers: two primes and four fakes that divide by a small number."""
    numbers = []
    while len(numbers) < 2:
        prime = rsa.random_prime(low, high)
        if prime not in numbers:
            numbers.append(prime)
    while len(numbers) < 6:
        fake = random.randint(low, high)
        if fake not in numbers and not rsa.is_prime(fake) and rsa.smallest_factor(fake) in fake_factors:
            numbers.append(fake)
    random.shuffle(numbers)
    return numbers


def exponent_choices(phi: int) -> list[int]:
    """Four values for e. Only one of them shares no factor with phi(n)."""
    small = range(3, 60)
    good = [e for e in small if rsa.gcd(e, phi) == 1]
    bad = [e for e in small if rsa.gcd(e, phi) > 1]
    odd = [e for e in bad if e % 2 == 1]  # odd numbers look more believable
    choices = [random.choice(good)] + random.sample(odd if len(odd) >= 3 else bad, 3)
    random.shuffle(choices)
    return choices


class KeyStage(StageScreen):
    number = 1
    chapter = "STAGE_1"
    brief_name = "RSA key generation"

    def build(self) -> None:
        level = self.state.level
        self.picked = []       # the numbers the player has tapped
        self.gcd_lines = 0     # how many gcd results are written so far
        self.tray = number_tray(*level["prime_range"], level["fake_factors"])
        self._draw_panels()

        board = self.board
        self.number_buttons = {}
        for place, number in enumerate(self.tray):
            x, y = 34 + place % 3 * 172, 102 + place // 3 * 62
            self.number_buttons[number] = board.button(
                x, y, 162, 52, str(number), partial(self.pick, number), "plain", 23, family="mono")
        self.check_button = board.button(378, 236, 164, 46, "Check", self.check_primes, enabled=False)

        self.say(self.words["start"])
        self.show_step("A prime number divides only by 1 and itself.")
        factors = ", ".join(str(f) for f in level["fake_factors"])
        self.ask("Two primes", f"Try dividing. Every number that is not prime here divides by one of these: {factors}.",
                 on_timeout=self.reveal_primes)

    def _draw_panels(self) -> None:
        board = self.board
        board.panel(16, 64, 544, 232, "Pick two prime numbers, p and q", "RSA")
        self.prime_note = board.text(34, 259, "Tap two numbers, then Check.", 15, colour=ui.GREY, anchor="w")

        board.panel(576, 64, 408, 232, self.words["lock"])
        board.picture(588, 112, "lock_open", tag="lock")
        self.lock_words = board.text(728, 108, "p = ?\nq = ?\n\nn = p \u00d7 q\n  = ?\n\u03c6(n) = (p-1)(q-1)\n  = ?", 17, family="mono")

        board.panel(16, 308, 544, 232, "Pick e, sharing no factor with \u03c6(n)", "RSA")
        self.exponent_note = board.text(34, 372, "First find the two primes.", 15, colour=ui.GREY)

        board.panel(576, 308, 408, 232, self.words["keys"])
        board.text(594, 346, "Public key (n, e): anyone can lock", 15, colour=ui.GREY)
        self.public_words = board.text(594, 366, "?", 23, True, family="mono")
        board.text(594, 408, self.words["private"], 15, colour=ui.GREY)
        self.private_words = board.text(594, 428, "?", 23, True, family="mono")

    # ------------------------------------------------------------- p and q

    def pick(self, number: int) -> None:
        """Tap a number to choose it, and tap again to let it go. A third tap replaces the first."""
        if number in self.picked:
            self.picked.remove(number)
        else:
            self.picked.append(number)
            if len(self.picked) > 2:
                self.number_buttons[self.picked.pop(0)].set(style="plain")
        self.number_buttons[number].set(style="picked" if number in self.picked else "plain")
        self.check_button.set(enabled=len(self.picked) == 2)

    def check_primes(self) -> None:
        fakes = [number for number in self.picked if not rsa.is_prime(number)]
        if not fakes:
            self.right(self.words["primes right"])
            self.use_primes(*self.picked)
            return

        for number in fakes:
            self.number_buttons[number].set(style="wrong", enabled=False)
            self.picked.remove(number)
        self.check_button.set(enabled=False)
        reasons = [f"{n} = {rsa.smallest_factor(n)} \u00d7 {n // rsa.smallest_factor(n)}" for n in fakes]
        self.show_step("Not prime: " + ",  ".join(reasons))
        self.wrong(f"{' and '.join(reasons)}, so that is not prime. Try again.")

    def reveal_primes(self) -> str:
        """Time ran out: use the two real primes, so the mission can go on."""
        primes = [number for number in self.tray if rsa.is_prime(number)]
        self.use_primes(*primes)
        return f"The primes were {primes[0]} and {primes[1]}. Now pick e."

    def use_primes(self, p: int, q: int) -> None:
        """Both primes are known: work out n and phi(n), then ask for e."""
        state, board = self.state, self.board
        state.p, state.q = p, q
        state.n = p * q
        state.phi = (p - 1) * (q - 1)

        for number, button in self.number_buttons.items():
            button.set(style="right" if number in (p, q) else "off", enabled=False)
        self.check_button.remove()
        board.change(self.prime_note, f"p = {p} and q = {q}. Only 1 and the number itself divide them.")
        board.change(self.lock_words, f"p = {p}\nq = {q}\n\nn = p \u00d7 q\n  = {state.n}\n"
                                      f"\u03c6(n) = (p-1)(q-1)\n  = {state.phi}")
        self.show_step(f"n = {p} \u00d7 {q} = {state.n}     \u03c6(n) = {p - 1} \u00d7 {q - 1} = {state.phi}")

        board.erase(self.exponent_note)
        self.exponent_buttons = {}
        for place, e in enumerate(exponent_choices(state.phi)):
            self.exponent_buttons[e] = board.button(
                34 + place * 129, 346, 120, 52, str(e), partial(self.pick_exponent, e), "plain", 23, family="mono")
        self.ask("Public number e", "Divide \u03c6(n) by the factors of each choice. The right one has no factor in common "
                                    "with \u03c6(n).", on_timeout=self.reveal_exponent)

    # ------------------------------------------------------------------ e and d

    def pick_exponent(self, e: int) -> None:
        if self.question is None:
            return
        common = rsa.gcd(e, self.state.phi)
        self._write_gcd(e, common)
        if common > 1:
            self.exponent_buttons[e].set(style="wrong", enabled=False)
            self.wrong(f"{e} and \u03c6(n) both divide by {common}, so nothing could undo the lock. Pick another.")
        else:
            self.right(self.words["ready"])
            self.make_keys(e)

    def reveal_exponent(self) -> str:
        """Time ran out: use the only value that works."""
        e = next(e for e in self.exponent_buttons if rsa.gcd(e, self.state.phi) == 1)
        self._write_gcd(e, 1)
        self.make_keys(e)
        return f"Only {e} works. Write down the private key d. You will need it in Stage 3."

    def _write_gcd(self, e: int, common: int) -> None:
        """Keep every gcd result on the panel, so the player can see why a value works or not."""
        verdict = "works" if common == 1 else "does not work"
        self.board.text(34, 414 + self.gcd_lines * 27, f"gcd({e}, {self.state.phi}) = {common}, so {e} {verdict}",
                        16, colour=ui.INK if common == 1 else ui.GREY, family="mono")
        self.gcd_lines += 1

    def make_keys(self, e: int) -> None:
        """Work out d, show both keys and close the lock."""
        state, board = self.state, self.board
        steps = []
        state.n, state.e, state.d = rsa.generate_keypair(state.p, state.q, e, steps)
        others = [str(value) for value in rsa.valid_exponents(state.phi) if value != e]
        steps.append(("Other e values", f"these would work too: {', '.join(others)}, ..."))
        self.add_steps("Stage 1: RSA keys", steps)

        for value, button in self.exponent_buttons.items():
            button.set(style="right" if value == e else "off", enabled=False)
        board.erase("lock")
        board.picture(588, 112, "lock_closed", tag="lock")
        board.change(self.public_words, f"({state.n}, {state.e})")
        board.change(self.private_words, f"({state.n}, {state.d})")
        board.box(594, 476, 372, 48, fill=board.accent, radius=8)
        board.text(780, 500, f"Write this down:  d = {state.d}", 18, True, anchor="center")
        self.show_step(f"d = inverse of {e} mod {state.phi} = {state.d}     "
                       f"check: {e} \u00d7 {state.d} mod \u03c6(n) = {(e * state.d) % state.phi}")
        self.next_button.set(enabled=True)
