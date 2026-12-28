"""
Every screen that is not a stage: title, how to play, leaderboard, choose level, story, result.
Owner: Member 2
"""

from functools import partial

from game import leaderboard, ui
from game.screen import Screen
from game.settings import CORRECT, DIFFICULTIES, HINT, WRONG
from game.state import clock

LESSON = (
    "Today, use AES instead of DES: a 56-bit DES key can be found by trying every key. "
    "Use SHA-256 instead of MD5: people can make two different files with the same MD5 digest."
)


class TitleScreen(Screen):
    """Screen 1: the title picture, the agent name and the Start button."""

    def draw(self) -> None:
        board = self.board
        board.picture(0, 0, "title")
        board.panel(726, 232, 250, 178, "Enter your agent name")
        self.name_box = board.entry(742, 270, 218, 42, self.game.last_name, limit=12, on_enter=self.start)
        board.button(742, 348, 218, 46, "Start mission", self.start, size=18)
        self.note = board.text(742, 319, "Up to 12 characters", 14, colour=ui.GREY)
        board.button(726, 612, 120, 46, "Leaderboard", partial(self.game.show, LeaderboardScreen), "plain", 15)
        board.button(856, 612, 120, 46, "How to play", partial(self.game.show, HowToPlayScreen), "plain", 15)
        self.name_box.focus()

    def start(self) -> None:
        name = self.name_box.get().strip()
        if not name:
            self.board.change(self.note, "Type a name first", ui.ALERT)
            self.name_box.focus()
            return
        self.game.new_mission(name)
        self.game.show(LevelScreen)


class HowToPlayScreen(Screen):
    """What happens in each stage, and how the points work."""

    METHODS = [["RSA"], ["DES"], ["RSA"], ["MD5"], ["RSA", "DES", "MD5"]]  # used in Stage 1 to 5

    def draw(self) -> None:
        board = self.board
        board.picture(0, 0, "back")
        board.text(40, 24, "How to play", 32, True, "#ffffff", "head")
        board.panel(40, 78, 920, 330)
        for row, (methods, words) in enumerate(zip(self.METHODS, self.story.HOW_TO_PLAY)):
            y = 98 + row * 61
            board.text(64, y + 14, f"Stage {row + 1}", 19, True, anchor="w")
            for place, method in enumerate(methods):
                board.tag(158 + place * 52, y + 4, method)
            board.text(330, y + 14, words, 16, width=610, anchor="w")

        board.panel(40, 424, 450, 160, "Points")
        board.text(56, 458, f"{ui.signed(CORRECT)}  a right answer\n{ui.signed(WRONG)}  a wrong answer, or running out of time\n"
                            f"{ui.signed(HINT)}  your first look at a hint", 17)
        board.panel(510, 424, 450, 160, "Good to know")
        board.text(526, 458, "All steps shows every calculation so far.\nTime attack gives each question a time limit.\n"
                             "Press Esc to leave a mission.", 17)
        board.button(828, 604, 132, 50, "Back", partial(self.game.show, TitleScreen))


class LevelScreen(Screen):
    """Screen 2: choose the difficulty, time attack and step view."""

    def draw(self) -> None:
        board, state = self.board, self.state
        board.picture(0, 0, "back")
        board.text(28, 24, f"Choose your level, Agent {state.agent_name}", 30, True, "#ffffff", "head")
        self.cards = {}
        for place, name in enumerate(DIFFICULTIES):
            self._draw_card(20 + place * 325, name, icons=place + 1)

        board.panel(20, 520, 635, 130)
        board.text(40, 552, "Time attack", 18, True, anchor="w")
        board.text(40, 578, "A time limit for every question", 14, colour=ui.GREY, anchor="w")
        self.time_button = board.button(252, 545, 76, 44, "", partial(self.switch, "time_attack"))
        board.text(356, 552, "Step view", 18, True, anchor="w")
        board.text(356, 578, "Show every calculation", 14, colour=ui.GREY, anchor="w")
        self.step_button = board.button(562, 545, 76, 44, "", partial(self.switch, "step_view"))
        board.text(40, 622, "Tip: turn time attack off for your first try.", 14, colour=ui.GREY, anchor="w")
        board.button(670, 520, 310, 130, "Go!", self.game.start_mission, size=34, family="head")
        self.on_key("<Return>", self.game.start_mission)
        self.refresh()

    def _draw_card(self, x: float, name: str, icons: int) -> None:
        board, level = self.board, DIFFICULTIES[name]
        mode = "ECB" if level["des_mode"] == "ECB" else "CBC + IV"
        blocks = "one block" if name == "Easy" else "many blocks"
        # The whole card is one big button. The words are drawn on top of it with the same tag.
        card = board.button(x, 84, 310, 416, "", partial(self.choose, name), "plain")
        board.text(x + 22, 104, name, 32, True, family="head", tag=card.tag)
        board.text(x + 22, 146, self.story.LEVEL_NAMES[name], 16, colour=ui.GREY, tag=card.tag)
        for place in range(icons):
            board.picture(x + 246 - place * 40, 106, "level", tag=card.tag)
        facts = [
            ("Primes", f"{level['prime_range'][0]} to {level['prime_range'][1]}"),
            ("Message", f"up to {level['message_letters'][1]} characters"),
            ("DES", f"{mode}, {blocks}"),
            ("Time", f"{level['time_limit']} seconds a question"),
            ("Stage 5", f"{level['deliveries']} deliveries to check"),
            ("Tricks", "one letter, hard to see" if level["hidden_tamper"] else "easy to spot"),
        ]
        for row, (label, value) in enumerate(facts):
            y = 190 + row * 34
            board.text(x + 22, y, label, 15, colour=ui.GREY, tag=card.tag)
            board.text(x + 100, y, value, 15, True, tag=card.tag)
        board.text(x + 22, 408, self.story.MESSAGE_LABEL, 15, colour=ui.GREY, tag=card.tag)
        board.text(x + 22, 432, self.story.SAMPLE_MESSAGES[name], 16, family="mono", width=270, tag=card.tag)
        self.cards[name] = card

    def choose(self, name: str) -> None:
        self.state.difficulty = name
        self.refresh()

    def switch(self, setting: str) -> None:
        setattr(self.state, setting, not getattr(self.state, setting))
        self.refresh()

    def refresh(self) -> None:
        for name, card in self.cards.items():
            card.set(style="picked" if name == self.state.difficulty else "plain")
        for button, on in ((self.time_button, self.state.time_attack), (self.step_button, self.state.step_view)):
            button.set(label="On" if on else "Off", style="right" if on else "plain")


class StoryScreen(Screen):
    """Screen 3: a comic in three panels. Next shows them one at a time."""

    def draw(self) -> None:
        self.shown = 0
        self.board.picture(0, 0, "back")
        self.board.text(28, 24, self.story.STORY_TITLE, 30, True, "#ffffff", "head")
        self.board.button(702, 606, 132, 50, "Skip", self.game.next, "plain")
        self.next_button = self.board.button(848, 606, 132, 50, "Next", self.show_next)
        self.on_key("<Return>", self.show_next)
        self.show_next()

    def show_next(self) -> None:
        panels = [self._hero, self._player, self._villain]
        if self.shown == len(panels):
            self.game.next()
            return
        panels[self.shown]()
        self.shown += 1
        if self.shown == len(panels):
            self.next_button.set(label="Let's go")

    def _hero(self) -> None:
        self.board.panel(20, 84, 310, 500)
        self.board.picture(57, 104, "hero_big")
        self._words(175, self.story.HERO, f"\u201c{self.story.HERO_SAYS}\u201d")

    def _player(self) -> None:
        board = self.board
        board.panel(345, 84, 310, 500)
        board.picture(402, 128, "pack_big")
        self._words(500, "You", f"Agent {self.state.agent_name}, {self.story.PLAYER_JOB}")
        board.text(500, 545, f"{self.story.START}\nto\n{self.story.FINISH}", 15, True, ui.GREY, anchor="center")

    def _villain(self) -> None:
        self.board.panel(670, 84, 310, 500)
        self.board.picture(707, 104, "villain_big")
        self._words(825, self.story.VILLAIN, f"\u201c{self.story.VILLAIN_SAYS}\u201d")

    def _words(self, middle: float, name: str, words: str) -> None:
        self.board.text(middle, 352, name, 23, True, family="head", anchor="n", width=290)
        self.board.text(middle, 394, words, 18, anchor="n", width=270)


class ScoreTable:
    """The leaderboard table, used on the last screen and on the leaderboard screen."""

    def __init__(self, board, x, y, w, rows, level, mine=None):
        self.board, self.x, self.y, self.w, self.rows = board, x, y, w, rows
        self.level = level
        self.mine = mine       # the mission just finished, shown in colour
        self.order = "score"
        self.score_tab = board.button(x, y, 148, 38, "Highest score", partial(self.sort_by, "score"), size=15)
        self.time_tab = board.button(x + 156, y, 104, 38, "Fastest", partial(self.sort_by, "time"), size=15)
        self.refresh()

    def sort_by(self, order: str) -> None:
        self.order = order
        self.refresh()

    def refresh(self) -> None:
        board, x, w = self.board, self.x, self.w
        self.score_tab.set(style="picked" if self.order == "score" else "plain")
        self.time_tab.set(style="picked" if self.order == "time" else "plain")
        board.erase("table")

        if self.order == "score":
            entries = leaderboard.highest_scores(self.level)
        else:
            entries = leaderboard.fastest_players(self.level)
        top = self.y + 50
        for place, words in ((0, "Agent"), (w * 0.58, "Score"), (w * 0.79, "Time")):
            board.text(x + 44 + place * 0.9, top, words, 14, True, ui.GREY, tag="table")
        if not entries:
            board.text(x + 44, top + 32, f"No missions on {self.level} yet. Be the first!", 16, tag="table")
        for row, entry in enumerate(entries[:self.rows]):
            y = top + 24 + row * 30
            if entry == self.mine:
                board.box(x, y, w, 28, fill=board.accent, outline="", radius=6, tag="table")
            board.text(x + 12, y + 14, str(row + 1), 16, True, ui.GREY, anchor="w", tag="table")
            board.text(x + 44, y + 14, entry["name"], 16, entry == self.mine, anchor="w", tag="table")
            board.text(x + 44 + w * 0.58 * 0.9, y + 14, str(entry["score"]), 16, True, anchor="w", tag="table")
            board.text(x + 44 + w * 0.79 * 0.9, y + 14, clock(entry["seconds"]), 16, anchor="w", tag="table")


class LeaderboardScreen(Screen):
    """The leaderboard, opened from the title screen."""

    def draw(self) -> None:
        board = self.board
        board.picture(0, 0, "back")
        board.text(150, 24, "Leaderboard", 32, True, "#ffffff", "head")
        board.panel(150, 84, 700, 500)
        self.level_tabs = {}
        for place, name in enumerate(DIFFICULTIES):
            self.level_tabs[name] = board.button(530 + place * 102, 100, 96, 38, name, partial(self.pick, name), size=15)
        self.table = ScoreTable(board, 170, 100, 660, 13, self.state.difficulty)
        board.button(718, 604, 132, 50, "Back", partial(self.game.show, TitleScreen))
        self.pick(self.state.difficulty)

    def pick(self, level: str) -> None:
        for name, tab in self.level_tabs.items():
            tab.set(style="picked" if name == level else "plain")
        self.table.level = level
        self.table.refresh()


class ResultScreen(Screen):
    """Screen 10: the ending, the score, the leaderboard and what to remember."""

    def draw(self) -> None:
        board, state = self.board, self.state
        try:
            mine = leaderboard.add_entry(state.agent_name, state.difficulty, state.score, state.elapsed())
            saved = ""
        except OSError as problem:
            mine, saved = None, f"The score could not be saved: {problem.strerror}"

        heading, words = self.story.ENDINGS[state.ending]
        board.picture(0, 0, "back")
        board.panel(20, 20, 400, 500)
        board.picture(55, 40, "ending_good" if state.ending == "good" else "ending_bad")
        board.box(55, 40, 330, 250, fill="", radius=0)
        board.text(220, 300, heading, 25, True, family="head", anchor="n", width=370)
        board.text(220, 336, words, 16, anchor="n", width=350)
        # Two columns of ticks and crosses: was each question right the first time?
        board.text(42, 388, "Right first time?", 14, True, ui.GREY)
        for place, (question, right) in enumerate(state.answers):
            x, y = 42 + place % 2 * 190, 412 + place // 2 * 25
            board.text(x, y, "\u2713" if right else "\u2717", 17, True, "#2f7d32" if right else ui.ALERT)
            board.text(x + 22, y, question, 15)

        board.panel(436, 20, 544, 84)
        board.text(456, 62, f"Score {state.score}", 30, True, family="head", anchor="w")
        board.text(708, 62, f"Time {clock(state.elapsed())}", 24, True, family="head", anchor="w")
        board.text(960, 62, state.difficulty, 18, True, ui.GREY, anchor="e")

        board.panel(436, 116, 544, 404)
        ScoreTable(board, 456, 132, 504, 9, state.difficulty, mine)
        if saved:
            board.text(456, 496, saved, 14, colour=ui.ALERT)

        board.panel(20, 532, 960, 66)
        board.text(40, 565, "Remember", 18, True, anchor="w")
        board.text(144, 565, LESSON, 15, width=816, anchor="w")
        board.button(702, 612, 132, 50, "Exit", self.game.quit, "plain")
        board.button(848, 612, 132, 50, "Play again", partial(self.game.show, TitleScreen))
