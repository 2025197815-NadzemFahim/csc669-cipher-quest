"""
Stage 4: Message Hashing using MD5 (Challenge 4)
Owner: Member 3

1. The MD5 digest (32 hex characters) of the original message, with the padding step
   and the values A, B, C, D after each of the four rounds.
2. Avalanche challenge: the player changes one character and hashes again.
   The game shows the new digest and asks how many of the 128 bits changed.
3. The packet is packed: DES ciphertext + RSA-locked DES key + MD5 digest.

Reads:  state.message, state.ciphertext, state.iv, state.encrypted_key
Writes: state.digest, state.packet
"""

from functools import partial

from algorithms import md5
from game import ui
from game.screen import StageScreen

BIT_CHOICES = [8, 32, 64, 128]


def letters_changed(old: str, new: str) -> int:
    """How many places differ? -1 if letters were added or removed."""
    if len(old) != len(new):
        return -1
    return sum(a != b for a, b in zip(old, new))


def closest_choice(bits: int) -> int:
    """The answer button nearest to the real number of changed bits."""
    return min(BIT_CHOICES, key=lambda choice: abs(choice - bits))


class DigestStage(StageScreen):
    number = 4
    chapter = "STAGE_4"
    brief_name = "MD5 message hashing"

    def build(self) -> None:
        board, state = self.board, self.state
        self.data = state.message.encode("ascii")
        self.steps = []
        self.bits = None  # how many bits the player's change flipped, once known
        state.digest = md5.md5_hex(self.data, self.steps)
        self.add_steps("Stage 4: MD5 of the message", self.steps)

        board.panel(16, 64, 456, 126, "Padding", "MD5")
        self._draw_padding()
        board.panel(16, 202, 456, 230, "A, B, C, D after each round", "MD5")
        for place, name in enumerate("ABCD"):
            board.text(146 + place * 82, 251, name, 15, True, ui.GREY, anchor="center")

        board.panel(488, 64, 496, 126, self.words["digest"], "MD5")
        board.picture(500, 98, "seal")
        self.hash_button = board.button(624, 116, 200, 48, self.words["button"], self.make_digest, size=18)
        board.panel(488, 202, 496, 230, "Change one character", "MD5")
        board.text(506, 240, self.words["wait"], 16, colour=ui.GREY, tag="wait")

        board.panel(16, 444, 968, 96, self.words["pack"])
        board.picture(28, 476, "pack_small")
        board.text(100, 504, self.words["pack wait"], 16, colour=ui.GREY, anchor="w", tag="packet")

        self.show_step("MD5 fills whole chunks of 64 bytes. The last 8 bytes hold the length of the message.")
        self.next_button.set(label="Send it")
        self.say(self.words["start"])

    def _draw_padding(self) -> None:
        """A bar with the message, the byte 80, the zeros and the length, drawn to scale."""
        length = len(self.data)
        total = len(md5.pad_message(self.data))
        parts = [
            (f"{length} characters", length, ui.SAND),
            ("80", 1, ui.ALERT),
            (f"{total - length - 9} zeros", total - length - 9, "#e6dfd7"),
            ("length", 8, "#d9c3ee"),
        ]
        board, x = self.board, 34
        for words, size, colour in parts:
            width = 420 * size / total
            board.box(x, 104, width, 30, fill=colour, outline="", radius=0)
            if width > 90 or words == "length" and width > 50:
                board.text(x + width / 2, 119, words, 14, anchor="center")
            x += width
        board.box(34, 104, 420, 30, fill="", radius=0)
        board.text(34, 146, f"{length} + 1 (the byte 80) + {total - length - 9} zeros + 8 (length) = {total} bytes", 15)

    # ------------------------------------------------------------- the digest

    def make_digest(self) -> None:
        """Show the four rounds one by one, then the digest."""
        self.hash_button.remove()
        rounds = [value for label, value in self.steps if label.startswith("Chunk 1 after round")]
        for place, values in enumerate(rounds):
            self.later(place * 260, partial(self.show_round, place, values))
        self.later(4 * 260, self.show_digest)

    def show_round(self, place: int, values: str) -> None:
        y = 266 + place * 31
        self.board.text(34, y, f"Round {place + 1}", 16, True)
        for column, value in enumerate(values.split()):
            self.board.text(146 + column * 82, y + 11, value, 16, family="mono", anchor="center")
        self.show_step(f"After round {place + 1} (steps {place * 16 + 1} to {place * 16 + 16}):  {values}")

    def show_digest(self) -> None:
        board, state = self.board, self.state
        chunks = len(md5.pad_message(self.data)) // 64
        more = "" if chunks == 1 else f" This is chunk 1 of {chunks}."
        board.text(34, 394, f"Then the starting values are added.{more}", 15, colour=ui.GREY)
        board.text(598, 106, state.digest, 19, True, family="mono", width=372)
        board.text(598, 140, self.words["same"], 15,
                   colour=ui.GREY, width=372)

        board.erase("wait")
        self.message_box = board.entry(506, 240, 324, 44, state.message, limit=len(state.message),
                                      on_enter=self.hash_again)
        self.again_button = board.button(840, 240, 126, 44, self.words["again"], self.hash_again, size=15)
        self.message_box.focus()
        self.say(self.words["swap"])
        self.ask("Avalanche", "Swap one letter for another. A good hash changes about half of its 128 bits, "
                              "even for a tiny change.", on_timeout=self.reveal)

    # ------------------------------------------------------ the avalanche effect

    def hash_again(self) -> None:
        if self.question is None:
            return
        changed = self.message_box.get()
        if letters_changed(self.state.message, changed) != 1:
            self.say("Swap exactly one character. Do not add or remove any.", "bad")
            return
        self.show_new_digest(changed)
        self.say("The marks show what is different. How many of the 128 bits changed? Pick the closest number.")

    def show_new_digest(self, changed: str) -> None:
        """Hash the changed message and mark every character of the digest that is different."""
        board, state = self.board, self.state
        new_digest = md5.md5_hex(changed.encode("ascii"))
        self.bits = md5.bits_changed(state.digest, new_digest)
        self.add_steps("Stage 4: one character changed", [
            ("Changed message", changed), ("New digest", new_digest),
            ("Bits changed", f"{self.bits} of 128"),
        ])
        self.message_box.lock()
        self.again_button.set(enabled=False)
        board.text(506, 291, "New digest", 14, colour=ui.GREY)
        board.compare(506, 314, new_digest, state.digest, 19)
        self.bits_words = board.text(506, 350, "Bits changed, closest to:", 16, True)
        self.bit_buttons = {}
        for place, number in enumerate(BIT_CHOICES):
            self.bit_buttons[number] = board.button(506 + place * 117, 378, 108, 42, str(number),
                                                    partial(self.pick, number), "plain", 20)

    def pick(self, number: int) -> None:
        if self.question is None:
            return
        if number == closest_choice(self.bits):
            self.right(f"{self.bits} of 128 bits changed from one tiny swap. That is the avalanche effect. Send it!")
            self.pack()
        else:
            self.bit_buttons[number].set(style="wrong", enabled=False)
            self.wrong("Look at how much of the digest is marked, then try again.")

    def reveal(self) -> str:
        """Time ran out: make the change for the player if needed, and show the answer."""
        if self.bits is None:
            first = self.state.message[0]
            self.message_box.set(("X" if first != "X" else "Y") + self.state.message[1:])
            self.show_new_digest(self.message_box.get())
        self.pack()
        return f"{self.bits} of the 128 bits changed. Now send the packet."

    # -------------------------------------------------------------- the packet

    def pack(self) -> None:
        """Put the three parts together, ready for the road."""
        board, state = self.board, self.state
        for number, button in self.bit_buttons.items():
            button.set(style="right" if number == closest_choice(self.bits) else "off", enabled=False)
        board.change(self.bits_words, f"{self.bits} of 128 bits changed")
        self.show_step(f"XOR the two digests and count the 1s:  {self.bits} of 128 bits are different")

        state.packet = {
            "ciphertext": state.ciphertext,
            "iv": state.iv,
            "encrypted_key": list(state.encrypted_key),
            "digest": state.digest,
        }
        board.erase("packet")
        locked = " ".join(str(number) for number in state.encrypted_key)
        parts = [
            ("DES", "DES ciphertext" + (" + IV" if state.iv else ""), state.ciphertext.hex().upper()),
            ("RSA", "RSA-locked DES key", locked),
            ("MD5", "MD5 digest", state.digest),
        ]
        for place, (method, words, value) in enumerate(parts):
            x = 100 + place * 292
            board.tag(x, 482, method, words)
            shown = value if len(value) <= 32 else value[:31] + "\u2026"
            board.text(x, 509, shown, 15, family="mono")
        self.next_button.set(enabled=True)
