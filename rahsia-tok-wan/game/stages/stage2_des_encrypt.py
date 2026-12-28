"""
Stage 2: DES Key Generation and Encryption (Challenge 2)
Owner: Member 1

This stage has two screens.

MessageStage (screen 5): the key and the message
1. A random 64-bit DES key in hex, or 8 characters typed by the player.
2. The 16 round subkeys, shown when the player asks for them.
3. The message, cut into 64-bit blocks with PKCS#7 padding, and block 1 in binary.

RoundsStage (screen 6): the 16 rounds
4. Every press of the button is one Feistel round. L and R are shown after each one.
5. The ciphertext in hex.
6. Mini-challenge: read one number from an S-box, using a real value from one of the rounds.

Reads:  state.level
Writes: state.des_key, state.iv, state.message, state.ciphertext
"""

import random
from functools import partial

from algorithms import des
from algorithms.des_tables import SBOXES
from game import ui
from game.screen import StageScreen

PADDING = "#ffc9ad"  # the colour behind padding bytes


def sbox_question(steps: list) -> tuple:
    """
    Turn one real S-box lookup from the rounds into a question.
    Return (round number, box number, the 6 bits, the answer, four choices).
    """
    round_number = random.randint(1, 16)
    box = random.randint(1, 8)
    # The step list holds eight groups of 6 bits for every round, one group for each S-box.
    groups = dict(steps)[f"Round {round_number} XOR subkey"].split()
    six_bits = int(groups[box - 1], 2)
    answer = des.sbox_lookup(box, six_bits)

    choices = [answer] + random.sample([number for number in range(16) if number != answer], 3)
    random.shuffle(choices)
    return round_number, box, six_bits, answer, choices


class MessageStage(StageScreen):
    number = 2
    chapter = "STAGE_2A"
    brief_name = "DES key and message"

    def build(self) -> None:
        board, state = self.board, self.state
        self.mode = state.level["des_mode"]
        self.shortest, self.longest = state.level["message_letters"]
        self.key_box = None
        self.subkeys_shown = False
        if self.mode == "CBC":
            state.iv = des.generate_key()  # any 8 random bytes will do

        board.panel(16, 64, 384, 190, "DES key, 64 bits", "DES")
        if state.iv:
            mode_words = f"CBC mode, IV {state.iv.hex(' ').upper()}"
        else:
            mode_words = "ECB mode: every block is hidden on its own"
        board.text(34, 226, mode_words, 14, colour=ui.GREY, anchor="w")
        board.button(34, 158, 168, 42, "New random key", self.random_key, "plain", 15)
        board.button(212, 158, 170, 42, "Type 8 characters", self.open_key_box, "plain", 15)

        board.panel(16, 266, 384, 274, "16 subkeys, one for each round", "DES")
        self.subkeys_button = board.button(98, 384, 220, 46, "View 16 subkeys", self.show_subkeys, "plain")

        board.panel(416, 64, 568, 476, self.words["message"], "DES")
        self.message_box = board.entry(434, 102, 532, 44, self.story.SAMPLE_MESSAGES[state.difficulty],
                                       limit=self.longest, on_change=self.message_changed, size=19)
        self.count_words = board.text(434, 154, "", 15, colour=ui.GREY)

        self.random_key()
        self.message_changed()
        self.message_box.focus()
        self.next_button.set(enabled=True)
        self.show_step("1 character = 1 byte = 8 bits, so 8 characters fill one 64-bit block.")
        self.say(self.words["start"])

    # ----------------------------------------------------------------- the key

    def random_key(self) -> None:
        self._close_key_box()
        self.use_key(des.generate_key())

    def open_key_box(self) -> None:
        """Show a text box for the player's own key."""
        if self.key_box is None:
            self.board.erase("key")
            self.key_box = self.board.entry(34, 104, 240, 44, limit=8, on_enter=self.typed_key, size=20, family="mono")
            self.use_button = self.board.button(284, 104, 98, 44, "Use it", self.typed_key, size=15)
            self.key_box.focus()

    def typed_key(self) -> None:
        letters = self.key_box.get()
        if len(letters) != 8:
            self.say(f"A DES key needs exactly 8 characters. You typed {len(letters)}.", "bad")
            return
        self._close_key_box()
        self.use_key(des.key_from_text(letters))
        self.say(f"Your key is \u201c{letters}\u201d. In hex it is {self.state.des_key.hex(' ').upper()}.")

    def _close_key_box(self) -> None:
        if self.key_box is not None:
            self.key_box.remove()
            self.use_button.remove()
            self.key_box = None

    def use_key(self, key: bytes) -> None:
        self.state.des_key = key
        self.board.erase("key")
        self.board.text(34, 126, key.hex(" ").upper(), 25, True, family="mono", anchor="w", tag="key")
        if self.subkeys_shown:
            self.show_subkeys()

    def show_subkeys(self) -> None:
        """Write K1 to K16 in two columns."""
        self.subkeys_shown = True
        self.subkeys_button.remove()
        self.board.erase("subkeys")
        for place, subkey in enumerate(des.des_subkeys(self.state.des_key)):
            x, y = 34 + place // 8 * 180, 304 + place % 8 * 28
            self.board.text(x, y + 11, f"K{place + 1}", 16, True, anchor="w", tag="subkeys")
            self.board.text(x + 38, y + 12, f"{subkey:012X}", 16, family="mono", anchor="w", tag="subkeys")
        self.show_step("Each subkey: PC-1 picks 56 key bits, both halves shift left, then PC-2 picks 48 bits.")

    # ------------------------------------------------------------- the message

    def message_changed(self) -> None:
        """Runs after every letter: cut the message into blocks again and redraw them."""
        board = self.board
        words = self.message_box.get()
        padded = des.pad(words.encode("ascii"))
        added = len(padded) - len(words)
        blocks = [padded[start:start + 8] for start in range(0, len(padded), 8)]
        plural = "" if len(blocks) == 1 else "s"
        board.change(self.count_words, f"{len(words)} of {self.longest} characters, {len(blocks)} block{plural}. "
                                       f"Orange is PKCS#7 padding: {added} \u00d7 the byte {added:02}")
        board.erase("blocks")

        # With few blocks there is room to show the hex of each one too.
        roomy = len(blocks) <= 10
        height, step = (58, 66) if roomy else (36, 42)
        for number, block in enumerate(blocks):
            x, y = 434 + number % 5 * 107, 184 + number // 5 * step
            board.box(x, y, 102, height, radius=6, tag="blocks")
            for place, byte in enumerate(block):
                self._letter(x + 4 + place * 11.75, y + 5, byte, padding=number * 8 + place >= len(words))
            if roomy:
                board.text(x + 51, y + 45, block.hex().upper(), 10.5, colour=ui.GREY, family="mono",
                           anchor="center", tag="blocks")

        # Text to binary: every letter of block 1 above its 8 bits.
        rows = (len(blocks) + 4) // 5
        top = max(284, 184 + rows * step + 8)
        board.text(434, top, "Block 1 in binary: 8 bits for each character", 16, True, tag="blocks")
        for place, byte in enumerate(blocks[0]):
            x, padding = 434 + place * 67, place >= len(words)
            board.box(x, top + 30, 63, 58, fill=PADDING if padding else "#ffffff", radius=6, tag="blocks")
            board.text(x + 31.5, top + 46, f"{byte:02}" if padding else chr(byte), 18, True, family="mono",
                       anchor="center", tag="blocks")
            board.text(x + 31.5, top + 72, f"{byte:08b}", 12.5, family="mono", anchor="center", tag="blocks")

        if self.mode == "CBC":
            mode = "In CBC mode each block is first mixed with the hidden block before it, and block 1 with the IV."
        else:
            mode = "In ECB mode every block is hidden on its own."
        board.text(434, top + 102, f"DES works on these bits, not on the letters. Every block takes 16 rounds. {mode}",
                   15, colour=ui.GREY, width=530, tag="blocks")

    def _letter(self, x: float, y: float, byte: int, padding: bool) -> None:
        """One character of a block, or a padding byte on orange."""
        if padding:
            self.board.box(x, y, 11.75, 26, fill=PADDING, outline="", radius=0, tag="blocks")
        self.board.text(x + 6, y + 13, str(byte) if padding else chr(byte), 16, family="mono", anchor="center",
                        tag="blocks")

    def next_pressed(self) -> None:
        words = self.message_box.get()
        if len(words) < self.shortest:
            need = "Write something first." if self.shortest == 1 else \
                f"This level needs at least {self.shortest} characters, so there is more than one block."
            self.say(need, "bad")
            self.message_box.focus()
            return
        self.state.message = words
        binary = " ".join(f"{byte:08b}" for byte in words.encode("ascii"))
        self.add_steps("Stage 2: text to binary", [("Message", words), ("In binary", binary)])
        self.game.next()


class RoundsStage(StageScreen):
    number = 2
    chapter = "STAGE_2B"
    brief_name = "DES encryption"

    def build(self) -> None:
        state, board = self.state, self.board
        # The real encryption happens here, once. The button then shows it round by round.
        self.steps = []
        state.ciphertext = des.des_encrypt(state.message.encode("ascii"), state.des_key,
                                           state.level["des_mode"], state.iv, self.steps)
        self.add_steps("Stage 2: DES, block 1", self.steps)
        self.results = dict(self.steps)
        self.round = 0        # rounds shown so far
        self.moving = False   # is the tool still moving?

        board.panel(16, 64, 330, 476)
        # The tool is drawn in three layers, so one part can move between the other two.
        board.picture(56, 78, "tool_back")
        self.block_words = board.text(181, 157, "", 24, True, family="mono", anchor="center")
        self.tool = board.picture(56, 78, "tool_move")
        board.picture(56, 78, "tool_front")
        self.show_block(state.message[:8])
        self.round_words = board.text(181, 352, "Round 0 of 16", 24, True, family="head", anchor="center")
        self.track = [board.box(34 + place * 18.5, 376, 16, 14, fill="#efe8e0", outline="", radius=3)
                      for place in range(16)]
        self.round_note = board.text(181, 418, self.words["round"], 15, colour=ui.GREY,
                                       width=290, anchor="center")
        self.round_button = board.button(34, 448, 180, 56, self.words["button"], self.do_round, size=22, family="head")
        self.all_button = board.button(224, 448, 104, 56, "All 16", self.do_all, "plain")
        board.text(181, 522, "The space bar works too", 14, colour=ui.GREY, anchor="center")
        self.on_key("<space>", self.do_round)

        board.panel(362, 64, 622, 186, "Block 1 after each round: L | R", "DES")
        board.panel(362, 260, 622, 192, method="DES")
        board.text(425, 270, "S-box question", 16, True, tag="question")
        board.text(380, 300, "It appears after round 16.", 15, colour=ui.GREY, tag="question")
        board.panel(362, 462, 622, 78, "Ciphertext", "DES")

        first = self.results["After IP"].split(" | ")
        self.show_step(f"After the first shuffle (IP):  L0 = {first[0]}   R0 = {first[1]}")
        self.say(self.words["start"])

    # ---------------------------------------------------------- the 16 rounds

    def show_block(self, words: str) -> None:
        """Some tools have room to show what block 1 looks like now."""
        if self.story.TOOL_SHOWS_BLOCK:
            self.board.change(self.block_words, words=words)

    def do_round(self) -> None:
        """One round: move the tool, then show the new L and R."""
        if self.moving or self.round == 16:
            return
        self.moving = True
        px, moves = self.board.px, self.story.TOOL_MOVES
        for step, (right, down) in enumerate(moves):
            self.later(step * 14, partial(self.board.canvas.move, self.tool, px(right), px(down)))
        self.later(len(moves) * 14, self.show_round)

    def do_all(self) -> None:
        """Keep going until round 16."""
        self.round_button.set(enabled=False)
        self.all_button.set(enabled=False)
        self.do_round()
        if self.round < 16:
            self.later(150, self.do_all)

    def show_round(self) -> None:
        self.moving = False
        self.round += 1
        number, board = self.round, self.board
        left, right = self.results[f"Round {number} L | R"].split(" | ")
        x, y = 380 + (number - 1) // 8 * 304, 94 + (number - 1) % 8 * 18.6
        board.text(x, y + 9, f"Round {number}", 14, colour=ui.GREY, anchor="w")
        board.text(x + 72, y + 9, f"{left} | {right}", 16, family="mono", anchor="w")
        board.change(self.round_words, f"Round {number} of 16")
        self.show_block(f"{left}\n{right}")
        board.change(self.track[number - 1], colour=ui.METHOD["DES"])
        self.show_step(f"Round {number}:  f(R, K{number}) = {self.results[f'Round {number} P']}   "
                       f"new R = old L XOR f = {right}")
        if number == 16:
            self.finish_rounds()

    def finish_rounds(self) -> None:
        board, state = self.board, self.state
        self.round_button.set(enabled=False)
        self.all_button.set(enabled=False)
        blocks = len(state.ciphertext) // 8
        board.change(self.round_note, "Nobody can read it now." if blocks == 1 else
                     f"All {blocks} blocks took the same 16 rounds.")
        cipher = state.ciphertext.hex().upper()
        board.text(380, 495, cipher, 13 if len(cipher) <= 164 else 11, family="mono", width=596)
        self.later(500, self.ask_sbox)

    # --------------------------------------------------------- the S-box question

    def ask_sbox(self) -> None:
        board = self.board
        round_number, self.box, self.six_bits, self.answer, choices = sbox_question(self.steps)
        board.erase("question")
        bits = f"{self.six_bits:06b}"
        board.text(425, 270, f"Round {round_number}: S-box {self.box} gets {bits}. What comes out?", 16, True)

        # The S-box itself: 4 rows and 16 columns.
        self.cells = {}
        for column in range(16):
            board.text(415 + column * 24, 308, str(column), 13, colour=ui.GREY, anchor="center")
        for row in range(4):
            y = 320 + row * 24
            board.text(390, y + 11, str(row), 13, colour=ui.GREY, anchor="center")
            for column in range(16):
                x = 403 + column * 24
                self.cells[row, column] = board.box(x, y, 23, 22, fill="#f3ede6", outline="", radius=3)
                board.text(x + 11.5, y + 11, str(SBOXES[self.box - 1][row][column]), 14, family="mono", anchor="center")
        self.read_words = board.text(403, 425, "Row = first and last bit. Column = the 4 bits in the middle.", 15,
                                     colour=ui.GREY)

        self.choice_buttons = {}
        for place, number in enumerate(choices):
            x, y = 806 + place % 2 * 84, 306 + place // 2 * 58
            self.choice_buttons[number] = board.button(x, y, 76, 50, str(number), partial(self.pick, number),
                                                       "plain", 22, family="mono")
        self.say(self.words["question"])
        self.ask("S-box lookup", f"In {bits}, the first and last bits are {bits[0]} and {bits[-1]}: that is the row in "
                                 f"binary. The middle bits {bits[1:5]} are the column.", on_timeout=self.reveal)

    def pick(self, number: int) -> None:
        if self.question is None:
            return
        if number == self.answer:
            self.right(f"S-box {self.box} turns 6 bits into 4 bits, so nobody can simply work backwards.")
            self.reveal()
        else:
            self.choice_buttons[number].set(style="wrong", enabled=False)
            self.wrong("Look again. The first and last bits give the row, the middle four give the column.")

    def reveal(self) -> str:
        """Light up the row, the column and the answer, then open the Next button."""
        row, column = des.sbox_position(self.six_bits)
        for (r, c), cell in self.cells.items():
            if r == row or c == column:
                self.board.change(cell, colour=ui.SAND)
        self.board.change(self.cells[row, column], colour=self.board.accent)
        for number, button in self.choice_buttons.items():
            button.set(style="right" if number == self.answer else "off", enabled=False)
        bits = f"{self.six_bits:06b}"
        words = f"Row {bits[0]}{bits[-1]} = {row}, column {bits[1:5]} = {column}, so the answer is {self.answer}."
        self.board.change(self.read_words, words, ui.INK)
        self.show_step(f"S-box {self.box}:  {bits} -> row {row}, column {column} -> {self.answer} = {self.answer:04b}")
        self.next_button.set(enabled=True)
        return words
