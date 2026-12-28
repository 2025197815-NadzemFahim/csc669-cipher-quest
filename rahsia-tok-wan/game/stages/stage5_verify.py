"""
Stage 5: Decryption and Integrity Verification (Challenge 5)
Owner: Member 3

The player is now the receiver. The same packet was sent more than once, and the villain
may have secretly changed some of them on the way. For every delivery:
1. RSA: open the DES key with the private key (n, d).
2. DES: decrypt the ciphertext (subkeys in reverse order).
3. MD5: hash the decrypted message and compare it with the digest in the packet.
4. Decide: AUTHENTIC or TAMPERED. Right earns points, wrong loses points.

Reads:  state.packet, state.n, state.d, state.level
Writes: state.ending
"""

import random

from algorithms import des, md5, rsa
from game import ui
from game.screen import StageScreen


# ---------------------------------------------------------- the villain's tricks

def damage_ciphertext(packet: dict) -> tuple[dict, str]:
    """
    Easy and Medium: change one byte of the ciphertext.
    Without the key the villain cannot choose the result:
    the whole 64-bit block with that byte decrypts to nonsense.
    """
    ciphertext = bytearray(packet["ciphertext"])
    place = random.randrange(len(ciphertext))
    ciphertext[place] ^= random.randint(1, 255)  # XOR with anything but 0 always changes it
    return {**packet, "ciphertext": bytes(ciphertext)}, f"changed byte {place + 1} of the ciphertext"


def new_letter(old: str) -> str:
    """A believable replacement: another number for a number, another vowel for a vowel."""
    if old.isdigit():
        return "9" if old != "9" else "1"
    for group in ("aeiou", "AEIOU"):
        if old in group:
            return random.choice(group.replace(old, ""))
    return "x" if old != "x" else "y"


def swap_one_letter(packet: dict, message: str) -> tuple[dict, str]:
    """
    Hard: change exactly one letter, without knowing the key.
    In CBC mode the first block is XORed with the IV after decryption. So changing one byte
    of the IV changes the same letter of block 1, and everything else still looks perfect.
    The villain only has to guess how the message starts.
    """
    first_block = message[:8]
    digits = [place for place, letter in enumerate(first_block) if letter.isdigit()]
    vowels = [place for place, letter in enumerate(first_block) if letter in "aeiouAEIOU"]
    place = random.choice(digits or vowels or range(len(first_block)))

    old, new = first_block[place], new_letter(first_block[place])
    iv = bytearray(packet["iv"])
    iv[place] ^= ord(old) ^ ord(new)
    return {**packet, "iv": bytes(iv)}, f"changed one byte of the IV, which turned \u201c{old}\u201d into \u201c{new}\u201d"


def readable(data: bytes) -> str:
    """Show bytes as text, with a small square for everything that is not a normal character."""
    return "".join(chr(byte) if 32 <= byte < 127 else "\u25a1" for byte in data)


class VerifyStage(StageScreen):
    """One delivery. When there are more to come, the same screen simply starts again."""

    number = 5
    chapter = "STAGE_5"
    brief_name = "Decryption and integrity check"

    def build(self) -> None:
        state = self.state
        state.delivery += 1
        self.last_one = state.delivery == state.level["deliveries"]
        self.next_button.set(label="Finish" if self.last_one else "Next one")

        # A coin flip decides whether the villain got to this packet first.
        self.packet, self.trick = state.packet, ""
        if random.random() < state.level["tamper_chance"]:
            if state.level["hidden_tamper"]:
                self.packet, self.trick = swap_one_letter(state.packet, state.message)
            else:
                self.packet, self.trick = damage_ciphertext(state.packet)

        self.des_key = self.message = self.digest = None  # not worked out yet
        self.steps = []
        self._draw_panels()
        self.show_step("The receiver works backwards: RSA first, then DES, then MD5.")
        self.say(self.words["start"])
        self.ask(f"Delivery {state.delivery}", "Press 1, 2 and 3. If even one letter of the message changed, the two "
                                               "digests are completely different.", on_timeout=self.reveal)

    def next_pressed(self) -> None:
        if self.last_one:
            self.state.stop_clock()
            self.game.next()
        else:
            self.game.show(VerifyStage)

    def _draw_panels(self) -> None:
        board, state = self.board, self.state
        board.panel(16, 64, 334, 190)
        board.text(183, 78, f"Delivery {state.delivery} of {state.level['deliveries']}", 20, True, family="head", anchor="n")
        board.picture(44, 112, "pack_mid")
        board.picture(204, 110, "villain_mid", tag="villain")
        board.text(183, 240, "Changed on the way?", 15, colour=ui.GREY, anchor="center")

        board.panel(16, 266, 334, 274, "Open it in order")
        self.rsa_button = board.button(32, 302, 302, 46, "1  RSA: unlock the DES key", self.unlock_key, "RSA", 17)
        self.des_button = board.button(32, 382, 302, 46, self.words["step 2"], self.reveal_message, "DES", 17,
                                       enabled=False)
        self.md5_button = board.button(32, 462, 302, 46, self.words["step 3"], self.make_digest, "MD5", 17,
                                       enabled=False)

        board.panel(366, 64, 618, 126, self.words["message"])
        board.text(384, 118, "Still locked", 20, colour=ui.GREY, tag="message")
        board.panel(366, 202, 618, 172, self.words["compare"], "MD5")
        board.text(384, 236, "Digest inside the packet", 15, colour=ui.GREY)
        board.text(384, 259, self.packet["digest"], 23, True, family="mono")
        board.text(384, 299, self.words["make"], 15, colour=ui.GREY)
        board.text(384, 324, "?", 23, True, ui.GREY, "mono", tag="digest")

        board.panel(366, 386, 618, 154, self.words["question"])
        self.real_button = board.button(384, 424, 284, 60, "AUTHENTIC", lambda: self.decide(tampered=False),
                                        "plain", 21, enabled=False)
        self.fake_button = board.button(682, 424, 284, 60, "TAMPERED", lambda: self.decide(tampered=True),
                                        "plain", 21, enabled=False)
        board.text(384, 498, "Open the packet first.", 15, colour=ui.GREY, width=582, tag="verdict")

    # ------------------------------------------------------ the receiver's work

    def unlock_key(self) -> None:
        """Step 1: the private key opens the DES key."""
        state = self.state
        self.des_key = rsa.rsa_decrypt_bytes(self.packet["encrypted_key"], state.n, state.d, self.steps)
        self.rsa_button.set(style="right", enabled=False)
        self.des_button.set(enabled=True)
        self.board.text(40, 354, self.des_key.hex(" ").upper(), 16, True, family="mono")
        self.show_step(f"m = c^d mod n for each of the 8 numbers. The DES key is {self.des_key.hex().upper()}")

    def reveal_message(self) -> None:
        """Step 2: DES in reverse. Damaged ciphertext may even have broken padding."""
        level = self.state.level
        raw = des.decrypt_blocks(self.packet["ciphertext"], self.des_key, level["des_mode"], self.packet["iv"], self.steps)
        try:
            self.message = des.unpad(raw)
            padding = "The padding is fine."
        except ValueError:
            self.message = raw
            padding = "Even the padding is broken."
        words = readable(self.message)

        board = self.board
        board.erase("message")
        size = 26 if len(words) <= 38 else 18
        board.text(384, 104, words, size, True, width=586, tag="message")
        board.text(40, 434, padding, 15, colour=ui.GREY)
        self.des_button.set(style="right", enabled=False)
        self.md5_button.set(enabled=True)
        self.show_step("The same 16 rounds with the subkeys in reverse, K16 first and K1 last.")

    def make_digest(self) -> None:
        """Step 3: hash what arrived. Now the player can compare and decide."""
        self.digest = md5.md5_hex(self.message, self.steps)
        board = self.board
        board.erase("digest")
        board.text(384, 324, self.digest, 23, True, family="mono", tag="digest")
        self.md5_button.set(style="right", enabled=False)
        board.text(40, 514, "Compare the two digests.", 15, colour=ui.GREY)
        self.real_button.set(enabled=True)
        self.fake_button.set(enabled=True)
        board.erase("verdict")
        board.text(384, 498, self.words["same"], 15, colour=ui.GREY, tag="verdict")
        self.show_step(f"Received {self.packet['digest'][:12]}\u2026   computed {self.digest[:12]}\u2026")
        self.say(self.words["decide"])

    # ------------------------------------------------------------ the decision

    def decide(self, tampered: bool) -> None:
        if self.question is None:
            return
        # The digests are the proof. They differ exactly when the message was changed.
        really_tampered = self.digest != self.packet["digest"]
        if tampered == really_tampered:
            self.right(self.words["fake"] if really_tampered else
                       "The digests match, so not a single letter was changed.")
        else:
            self.state.ending = "fooled" if really_tampered else "wasted"
            self.wrong(self.words["fake"] if really_tampered else self.words["real"], close=True)
        self.show_truth(really_tampered, noticed=tampered)

    def reveal(self) -> str:
        """Time ran out: do the remaining steps and show the truth."""
        if self.des_key is None:
            self.unlock_key()
        if self.message is None:
            self.reveal_message()
        if self.digest is None:
            self.make_digest()
        tampered = self.digest != self.packet["digest"]
        if tampered:
            self.state.ending = "fooled"
        self.show_truth(tampered, noticed=False)
        return self.words["fake"] if tampered else self.words["real"]

    def show_truth(self, tampered: bool, noticed: bool) -> None:
        """Mark the differences and explain what happened on the way."""
        board = self.board
        self.add_steps(f"Stage 5: delivery {self.state.delivery}", self.steps)
        self.real_button.set(style="off" if tampered else "right", enabled=False)
        self.fake_button.set(style="right" if tampered else "off", enabled=False)
        board.erase("digest", "verdict")
        board.compare(384, 324, self.digest, self.packet["digest"], 23, True, tag="digest")
        if tampered:
            bits = md5.bits_changed(self.digest, self.packet["digest"])
            words = f"{self.story.VILLAIN} {self.trick}. {bits} of the 128 digest bits are different."
        else:
            words = f"{self.story.VILLAIN} never touched this one."
        board.text(384, 494, words, 15, True, width=582, tag="verdict")
        if tampered and noticed:
            board.erase("villain")
            board.picture(204, 110, "villain_caught", tag="villain")
        self.next_button.set(enabled=True)
