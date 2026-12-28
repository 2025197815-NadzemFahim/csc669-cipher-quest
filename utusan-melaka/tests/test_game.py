"""
Tests for the game itself: fair questions, the villain's tricks, pictures and sample messages,
the leaderboard, and whole missions played by the computer in a hidden window.
Owner: Member 2
"""

import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path

from algorithms import des, md5, rsa
from game import leaderboard, story, ui
from game.engine import Game
from game.menus import LevelScreen, ResultScreen, TitleScreen
from game.screen import Screen
from game.settings import CORRECT, DIFFICULTIES, HINT, WRONG
from game.stages.stage1_rsa_keygen import exponent_choices, number_tray
from game.stages.stage2_des_encrypt import RoundsStage, sbox_question
from game.stages.stage4_md5_hash import closest_choice
from game.stages.stage5_verify import VerifyStage, damage_ciphertext, readable, swap_one_letter


class TestQuestions(unittest.TestCase):
    """Every random question must have exactly one right answer."""

    def test_two_primes_and_four_fakes(self):
        for level in DIFFICULTIES.values():
            for _ in range(50):
                tray = number_tray(*level["prime_range"], level["fake_factors"])
                self.assertEqual(len(set(tray)), 6)
                self.assertEqual(sum(rsa.is_prime(number) for number in tray), 2)

    def test_one_good_exponent(self):
        for level in DIFFICULTIES.values():
            for _ in range(50):
                p, q = [n for n in number_tray(*level["prime_range"], level["fake_factors"]) if rsa.is_prime(n)]
                phi = (p - 1) * (q - 1)
                choices = exponent_choices(phi)
                self.assertEqual(len(set(choices)), 4)
                self.assertEqual(sum(rsa.gcd(e, phi) == 1 for e in choices), 1)

    def test_sbox_question(self):
        steps = []
        des.des_encrypt(b"SAMBAL", des.generate_key(), trace=steps)
        for _ in range(50):
            _, box, six_bits, answer, choices = sbox_question(steps)
            self.assertEqual(answer, des.sbox_lookup(box, six_bits))
            self.assertEqual(len(set(choices)), 4)
            self.assertIn(answer, choices)


class TestTricks(unittest.TestCase):
    """A changed packet must always give a different digest."""

    def setUp(self):
        self.key = des.generate_key()

    def open(self, packet, mode):
        raw = des.decrypt_blocks(packet["ciphertext"], self.key, mode, packet["iv"])
        try:
            return des.unpad(raw)
        except ValueError:
            return raw

    def test_damaged_ciphertext(self):
        for message in (b"SAMBAL", b"2 cawan cili, 1 inci belacan"):
            packet = {"ciphertext": des.des_encrypt(message, self.key), "iv": None}
            for _ in range(40):
                changed, _ = damage_ciphertext(packet)
                self.assertNotEqual(md5.md5_hex(self.open(changed, "ECB")), md5.md5_hex(message))

    def test_only_one_letter_changes_on_hard(self):
        iv = des.generate_key()
        for words in ("1 sudu garam, 2 cawan cili", "Goreng belacan", "9 ulas bawang", "??????????"):
            packet = {"ciphertext": des.des_encrypt(words.encode(), self.key, "CBC", iv), "iv": iv}
            for _ in range(20):
                changed, _ = swap_one_letter(packet, words)
                received = self.open(changed, "CBC").decode()
                self.assertEqual(sum(a != b for a, b in zip(words, received)), 1)
                self.assertEqual(received, readable(received.encode()))  # still looks like normal text


class TestStory(unittest.TestCase):
    """A missing picture or a message that does not fit would stop a mission."""

    def test_all_pictures_in_every_size(self):
        names = {file.name for file in (ui.ASSETS / "100").glob("*.png")}
        self.assertIn("title.png", names)
        for percent in ui.SCALES:
            self.assertEqual({file.name for file in (ui.ASSETS / str(percent)).glob("*.png")}, names, percent)

    def test_sample_messages_fit_their_level(self):
        for name, level in DIFFICULTIES.items():
            shortest, longest = level["message_letters"]
            self.assertTrue(shortest <= len(story.SAMPLE_MESSAGES[name]) <= longest, name)


class TestLeaderboard(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.real_file, leaderboard.FILE = leaderboard.FILE, Path(self.folder.name) / "scores.json"

    def tearDown(self):
        leaderboard.FILE = self.real_file
        self.folder.cleanup()

    def test_order(self):
        leaderboard.add_entry("Slow", "Easy", 70, 300)
        leaderboard.add_entry("Quick", "Easy", 70, 200)
        leaderboard.add_entry("Careless", "Easy", -15, 20)
        leaderboard.add_entry("Other level", "Hard", 80, 100)
        self.assertEqual([e["name"] for e in leaderboard.highest_scores("Easy")], ["Quick", "Slow", "Careless"])
        self.assertEqual([e["name"] for e in leaderboard.fastest_players("Easy")], ["Quick", "Slow"])

    def test_missing_or_broken_file(self):
        self.assertEqual(leaderboard.load(), [])
        leaderboard.FILE.write_text("not json", encoding="utf-8")
        self.assertEqual(leaderboard.load(), [])


class TestMission(unittest.TestCase):
    """The computer plays the game. The window stays hidden and the waiting is 20 times shorter."""

    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as problem:
            self.skipTest(f"no screen to draw on: {problem}")
        self.root.withdraw()
        self.errors = []
        self.root.report_callback_exception = lambda kind, error, trace: self.errors.append(error)
        self.folder = tempfile.TemporaryDirectory()
        self.real_file, leaderboard.FILE = leaderboard.FILE, Path(self.folder.name) / "scores.json"
        self.real_later = Screen.later
        Screen.later = lambda screen, wait, job: self.real_later(screen, max(1, wait // 20), job)
        self.game = Game(self.root, percent=100)

    def tearDown(self):
        if hasattr(self, "game"):
            Screen.later = self.real_later
            leaderboard.FILE = self.real_file
            self.folder.cleanup()
            self.root.update()
            self.game.quit()

    def wait_for(self, happened):
        """Keep the window alive until something has happened."""
        give_up = time.monotonic() + 10
        while not happened():
            self.root.update()
            self.assertEqual(self.errors, [])
            self.assertLess(time.monotonic(), give_up, "the game got stuck")

    def start(self, level, time_attack=True):
        self.game.screen.name_box.set("Tester")
        self.game.screen.start()
        self.assertIsInstance(self.game.screen, LevelScreen)
        self.game.screen.choose(level)
        self.game.state.time_attack = time_attack
        self.game.start_mission()
        self.game.next()

    def play_until_stage_5(self):
        """Answer everything correctly up to the packet."""
        game, state = self.game, self.game.state
        stage = game.screen
        for number in stage.tray:
            if rsa.is_prime(number):
                stage.number_buttons[number].press()
        stage.check_button.press()
        for e, button in stage.exponent_buttons.items():
            if rsa.gcd(e, state.phi) == 1:
                button.press()
        stage.next_button.press()

        game.screen.next_button.press()  # keep the sample recipe
        stage = game.screen
        self.assertIsInstance(stage, RoundsStage)
        stage.all_button.press()
        self.wait_for(lambda: stage.question)
        stage.choice_buttons[stage.answer].press()
        stage.next_button.press()

        stage = game.screen
        stage.lock_button.press()
        self.wait_for(lambda: stage.question)
        stage.key_box.set(str(state.d))
        stage.open_button.press()
        stage.next_button.press()

        stage = game.screen
        stage.hash_button.press()
        self.wait_for(lambda: stage.question)
        stage.message_box.set("*" + state.message[1:])
        stage.again_button.press()
        stage.bit_buttons[closest_choice(stage.bits)].press()
        stage.next_button.press()

    def check_delivery(self, truthfully=True):
        """Open one delivery and decide. Return True if it was a fake."""
        stage = self.game.screen
        self.assertIsInstance(stage, VerifyStage)
        for button in (stage.rsa_button, stage.des_button, stage.md5_button):
            button.press()
        fake = stage.digest != stage.packet["digest"]
        self.assertEqual(fake, bool(stage.trick))
        stage.decide(tampered=fake if truthfully else not fake)
        stage.next_button.press()
        return fake

    def test_perfect_mission_on_every_level(self):
        for name, level in DIFFICULTIES.items():
            with self.subTest(level=name):
                self.start(name)
                self.play_until_stage_5()
                for _ in range(level["deliveries"]):
                    self.check_delivery()
                self.assertIsInstance(self.game.screen, ResultScreen)
                state = self.game.state
                self.assertEqual(state.score, CORRECT * (5 + level["deliveries"]))
                self.assertTrue(all(right for _, right in state.answers))
                self.assertEqual(state.ending, "good")
                self.assertEqual(leaderboard.highest_scores(name)[0]["name"], "Tester")
                self.game.show(TitleScreen)

    def test_wrong_decisions_change_the_ending(self):
        self.start("Easy")
        self.play_until_stage_5()
        before = self.game.state.score
        deliveries = DIFFICULTIES["Easy"]["deliveries"]
        fakes = [self.check_delivery(truthfully=False) for _ in range(deliveries)]
        self.assertEqual(self.game.state.score, before + WRONG * deliveries)
        self.assertEqual(self.game.state.ending, "fooled" if fakes[-1] else "wasted")

    def run_out_of_time(self):
        """Pretend the clock has reached zero, and wait for the game to notice."""
        stage = self.game.screen
        question = stage.question
        question.ends_at = time.monotonic() - 1
        self.wait_for(lambda: stage.question is not question)

    def test_running_out_of_time_everywhere(self):
        """The game must show the answer and carry on, so a slow player can still finish."""
        game = self.game
        self.start("Hard")
        self.run_out_of_time()          # the two primes
        self.run_out_of_time()          # e
        game.screen.next_button.press()
        game.screen.next_button.press()  # the recipe has no question
        for start_button in ("all_button", "lock_button", "hash_button"):  # S-box, private key, avalanche
            stage = game.screen
            getattr(stage, start_button).press()
            self.wait_for(lambda: stage.question)
            self.run_out_of_time()
            stage.next_button.press()
        deliveries = DIFFICULTIES["Hard"]["deliveries"]
        for _ in range(deliveries):
            self.run_out_of_time()
            game.screen.next_button.press()

        self.assertIsInstance(game.screen, ResultScreen)
        self.assertEqual(game.state.score, WRONG * (5 + deliveries))
        self.assertFalse(any(right for _, right in game.state.answers))

    def test_hint_costs_points_once(self):
        self.start("Easy", time_attack=False)
        stage = self.game.screen
        stage.hint_button.press()
        stage.hint_button.press()
        self.assertEqual(self.game.state.score, HINT)
        self.assertEqual(stage.question.ends_at, 0)  # no time attack, so no time limit


if __name__ == "__main__":
    unittest.main()
