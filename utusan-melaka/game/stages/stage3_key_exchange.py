"""
Stage 3: Secure Key Exchange using RSA (Challenge 3)
Owner: Member 2

The receiver needs the DES key to read the message, but the key must not travel in the open.
1. The 8 bytes of the DES key are locked with the receiver's public key (n, e), one byte at a time,
   because n is too small to hold the whole 64-bit key.
2. The eight locked numbers are shown.
3. The player types the private key d. The game opens the numbers with (n, d)
   and checks that the DES key comes back exactly the same.

Reads:  state.des_key, state.n, state.e, state.d
Writes: state.encrypted_key
"""

from functools import partial

from algorithms import rsa
from game import ui
from game.screen import StageScreen


class KeyExchangeStage(StageScreen):
    number = 3
    chapter = "STAGE_3"
    brief_name = "Key exchange with RSA"

    def build(self) -> None:
        board, state = self.board, self.state
        board.panel(16, 64, 236, 304, "DES key, 8 bytes", "DES")
        for place, byte in enumerate(state.des_key):
            self._tile(32 + place % 2 * 106, 102 + place // 2 * 64, 98, f"{byte:02X}", f"= {byte}")

        board.panel(268, 64, 284, 304, self.words["lock"], "RSA")
        board.picture(346, 98, "lock_open", tag="lock")
        board.text(410, 244, "c = m\u1d49 mod n", 22, True, family="mono", anchor="center")
        board.text(410, 272, f"n = {state.n}, e = {state.e}", 15, colour=ui.GREY, family="mono", anchor="center")
        self.lock_button = board.button(320, 304, 180, 50, "Lock it", self.lock, size=19)

        board.panel(568, 64, 416, 304, "Locked key, 8 numbers", "RSA")
        board.text(776, 214, "Nothing locked yet", 16, colour=ui.GREY, anchor="center", tag="locked")

        board.panel(16, 380, 536, 160, "Open it with the private key d", "RSA")
        self.open_words = board.text(34, 420, self.words["wait"], 16,
                                     colour=ui.GREY, width=500)
        board.panel(568, 380, 416, 160, "What comes out")
        board.text(776, 466, "?", 34, True, ui.GREY, anchor="center", tag="opened")

        self.say(self.words["start"])
        self.show_step("n is too small for the whole 64-bit key, so RSA locks one byte at a time.")

    def _tile(self, x: float, y: float, w: float, words: str, small: str = "", fill: str = "#ffffff", tag: str = "") -> None:
        """A little box with a value, and an optional explanation under it."""
        self.board.box(x, y, w, 56, fill=fill, radius=7, tag=tag)
        self.board.text(x + w / 2, y + (20 if small else 28), words, 21, True, family="mono", anchor="center", tag=tag)
        if small:
            self.board.text(x + w / 2, y + 42, small, 14, colour=ui.GREY, anchor="center", tag=tag)

    # ----------------------------------------------------------------- locking

    def lock(self) -> None:
        """Lock all 8 bytes, then show the numbers one after another."""
        state = self.state
        steps = []
        state.encrypted_key = rsa.rsa_encrypt_bytes(state.des_key, state.n, state.e, steps)
        self.add_steps("Stage 3: lock the DES key with (n, e)", steps)

        self.lock_button.set(enabled=False)
        self.board.erase("locked", "lock")
        self.board.picture(346, 98, "lock_closed", tag="lock")
        for place in range(8):
            self.later(place * 130, partial(self.show_locked, place))
        self.later(8 * 130 + 200, self.ask_private_key)

    def show_locked(self, place: int) -> None:
        byte, number = self.state.des_key[place], self.state.encrypted_key[place]
        self._tile(584 + place % 2 * 196, 102 + place // 2 * 64, 188, str(number), fill=self.board.accent)
        self.show_step(f"Byte {place + 1}:  {byte:02X} = {byte}     "
                       f"{byte}^{self.state.e} mod {self.state.n} = {number}")

    # ----------------------------------------------------------------- opening

    def ask_private_key(self) -> None:
        board, state = self.board, self.state
        board.erase(self.open_words)
        board.text(34, 417, f"m = c\u1d48 mod n     n = {state.n}", 17, family="mono")
        board.text(34, 468, "d =", 21, True, family="mono", anchor="w")
        self.key_box = board.entry(80, 446, 300, 46, limit=9, digits_only=True, on_enter=self.open_lock, size=21,
                                   family="mono")
        self.open_button = board.button(392, 446, 142, 46, "Open", self.open_lock, size=18)
        self.key_box.focus()
        self.say(self.words["open"])
        self.ask("Private key d", f"You made d in Stage 1, where e \u00d7 d mod \u03c6(n) = 1. It is {state.d}.",
                 on_timeout=self.reveal)

    def open_lock(self) -> None:
        if self.question is None or not self.key_box.get():
            return
        d, state = int(self.key_box.get()), self.state
        try:
            opened = rsa.rsa_decrypt_bytes(state.encrypted_key, state.n, d)
        except ValueError:
            opened = None  # some answers were too big to be bytes

        if opened == state.des_key:
            self.right("The DES key came back exactly the same, and only the owner of d can do that.")
            self.show_opened()
        else:
            first = rsa.mod_pow(state.encrypted_key[0], d, state.n)
            self.show_step(f"With d = {d}, the first number opens to {first}. It should be {state.des_key[0]}.")
            self.wrong(f"d = {d} {self.words['wrong']}")

    def reveal(self) -> str:
        """Time ran out: open it with the real private key."""
        self.key_box.set(str(self.state.d))
        self.show_opened()
        return f"The private key was d = {self.state.d}."

    def show_opened(self) -> None:
        board, state = self.board, self.state
        steps = []
        opened = rsa.rsa_decrypt_bytes(state.encrypted_key, state.n, state.d, steps)
        self.add_steps("Stage 3: open it with (n, d)", steps)
        self.key_box.lock()
        self.open_button.set(enabled=False)
        board.erase("opened", "lock")
        board.picture(346, 98, "lock_open", tag="lock")
        for place, byte in enumerate(opened):
            self._tile(582 + place % 4 * 98, 416 + place // 4 * 60, 92, f"{byte:02X}", fill=ui.GOOD)
        self.show_step(f"First number:  {state.encrypted_key[0]}^{state.d} mod {state.n} = {opened[0]} = {opened[0]:02X}")
        self.next_button.set(enabled=True)
