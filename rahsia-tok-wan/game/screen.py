"""
What the screens have in common.
Owner: Member 2

Screen       One page of the game. It draws itself, and cleans up when the player leaves.
StageScreen  A page for one of the five stages. It adds the bar on top (clock, score, hint),
             the step view line, and the hero at the bottom who tells the player what to do.

A stage asks a question with ask(), then calls right() or wrong() when the player answers.
The clock, the points, the hint and running out of time are all handled here.
"""

import math
import time
from dataclasses import dataclass
from typing import Callable

from game import story, ui
from game.settings import CORRECT, HINT, WRONG
from game.state import clock


class Screen:
    def __init__(self, game):
        self.game = game
        self.board = game.board
        self.state = game.state
        self.story = story  # names, sentences and colours: see game/story.py
        self.jobs = []  # things that will happen in a moment, cancelled if the player leaves
        self.keys = []  # keyboard keys this screen listens to

    def draw(self) -> None:
        """Every screen writes its own version of this."""
        raise NotImplementedError

    def later(self, milliseconds: int, job: Callable) -> None:
        """Do something after a short wait, unless the player has left this screen by then."""
        self.jobs.append(self.game.root.after(milliseconds, job))

    def on_key(self, key: str, job: Callable) -> None:
        self.game.root.bind(key, lambda event: self.board.ready() and job())
        self.keys.append(key)

    def close(self) -> None:
        """Called by the game just before it shows the next screen."""
        for job in self.jobs:
            self.game.root.after_cancel(job)
        for key in self.keys:
            self.game.root.unbind(key)


@dataclass
class Question:
    name: str              # shown in the list on the last screen
    hint: str
    on_timeout: Callable   # shows the answer and returns a sentence about it
    ends_at: float         # when the time runs out, or 0 without time attack
    mistakes: int = 0
    hint_used: bool = False


class StageScreen(Screen):
    number = 0            # which of the five stages this is
    chapter = ""          # which words of the story it uses, for example "STAGE_1"
    brief_name = ""       # what the project brief calls this step

    def draw(self) -> None:
        self.words = getattr(self.story, self.chapter)
        self.question = None
        self.steps_page = None
        self.board.picture(0, 0, "back")
        self._draw_top()
        self._draw_bottom()
        self.build()
        self._tick()

    def build(self) -> None:
        """Every stage draws its own middle part here."""
        raise NotImplementedError

    def next_pressed(self) -> None:
        """What the button at the bottom right does. A stage can add its own checks first."""
        self.game.next()

    def close(self) -> None:
        super().close()
        self.close_steps()

    # ------------------------------------------------------ the top and bottom

    def _draw_top(self) -> None:
        board = self.board
        board.box(-4, -4, ui.WIDTH + 8, 55, fill=board.main, radius=0)
        for stage in range(1, 6):
            done = stage <= self.number
            board.box(16 + (stage - 1) * 28, 21, 23, 8, fill="#ffffff" if done else board.colours["main_dim"],
                      outline="", radius=4)
        title = f"Stage {self.number}: {self.words['title']}"
        board.text(172, 25, title, 21, True, "#ffffff", "head", anchor="w")
        title_width = board.font("head", 21, True).measure(title) / board.scale
        board.text(184 + title_width, 27, self.brief_name, 15, colour=board.colours["main_pale"], anchor="w")

        board.box(646, 9, 106, 32, radius=7)
        self.time_words = board.text(699, 25, "", 16, True, anchor="center")
        board.box(762, 9, 106, 32, radius=7)
        self.score_words = board.text(815, 25, f"Score {self.state.score}", 16, True, anchor="center")
        self.hint_button = board.button(878, 9, 106, 32, f"Hint {ui.signed(HINT)}", self.show_hint, "plain", 15, enabled=False)

    def _draw_bottom(self) -> None:
        board = self.board
        if self.state.step_view:
            board.box(16, 552, 968, 40, fill=ui.INK, outline="", radius=8)
            board.text(30, 572, "Step view", 14, True, board.accent, anchor="w")
        self.step_words = board.text(110, 572, "", 13, colour="#ffffff", family="mono", width=862, anchor="w")

        board.picture(16, 598, "hero_small")
        self.bubble = board.box(100, 604, 620, 62)
        self.bubble_words = board.text(116, 635, "", 15, width=590, anchor="w")
        board.button(732, 610, 110, 50, "All steps", self.open_steps, "plain", 15)
        self.next_button = board.button(852, 610, 132, 50, self.words.get("next", "Next"), self.next_pressed, enabled=False)

    def say(self, words: str, mood: str = "") -> None:
        """The hero talks. mood: "good" (green), "bad" (red) or nothing (white)."""
        colour = {"good": ui.GOOD, "bad": ui.BAD}.get(mood, ui.PAPER)
        self.board.change(self.bubble, colour=colour)
        self.board.change(self.bubble_words, words=words)

    # ------------------------------------------------------------ the step view

    def show_step(self, words: str) -> None:
        """Put the latest calculation on the black line, if the step view is on."""
        if self.state.step_view:
            self.board.change(self.step_words, words=words)

    def add_steps(self, chapter: str, steps: list) -> None:
        """Keep a list of (label, value) for the "All steps" page."""
        self.state.steps.append((chapter, steps))

    def open_steps(self) -> None:
        if self.steps_page is None:
            self.steps_page = ui.StepsPage(self.board, self.state.steps, self.close_steps)

    def close_steps(self) -> None:
        if self.steps_page is not None:
            self.steps_page.close()
            self.steps_page = None

    # ---------------------------------------------------- questions and points

    def ask(self, name: str, hint: str, on_timeout: Callable) -> None:
        """Open a question: the clock starts running and the Hint button wakes up."""
        limit = self.state.level["time_limit"]
        ends_at = time.monotonic() + limit if self.state.time_attack else 0
        self.question = Question(name, hint, on_timeout, ends_at)
        self.hint_button.set(enabled=True)

    def right(self, words: str) -> None:
        """The player answered correctly: points, and the question closes."""
        self._points(CORRECT)
        self._close_question(right_first_time=self.question.mistakes == 0)
        self.say(f"{self.story.RIGHT} {ui.signed(CORRECT)}. {words}", "good")

    def wrong(self, words: str, close: bool = False) -> None:
        """A wrong answer costs points. The player may try again, unless `close` is True."""
        self._points(WRONG)
        self.question.mistakes += 1
        if close:
            self._close_question(right_first_time=False)
        self.say(f"{self.story.WRONG} {ui.signed(WRONG)}. {words}", "bad")

    def show_hint(self) -> None:
        """The first look at a hint costs points. Looking again is free."""
        if not self.question.hint_used:
            self.question.hint_used = True
            self._points(HINT)
        self.say(f"Hint: {self.question.hint}")

    def _close_question(self, right_first_time: bool) -> None:
        self.state.answers.append((self.question.name, right_first_time))
        self.question = None
        self.hint_button.set(enabled=False)

    def _time_is_up(self) -> None:
        on_timeout = self.question.on_timeout
        self._points(WRONG)
        self._close_question(right_first_time=False)
        words = on_timeout()
        self.say(f"Time is up! {ui.signed(WRONG)}. {words}", "bad")

    def _points(self, points: int) -> None:
        self.state.score += points
        self.board.change(self.score_words, words=f"Score {self.state.score}")
        # A little number drops down from the score.
        colour = self.board.accent if points > 0 else "#ffb9ae"
        label = self.board.text(815, 56, ui.signed(points), 24, True, colour, "head", anchor="n")
        for step in range(1, 11):
            self.later(step * 50, lambda: self.board.canvas.move(label, 0, self.board.px(1)))
        self.later(900, lambda: self.board.erase(label))

    def _tick(self) -> None:
        """Five times a second: update the clock, and check whether time is up."""
        question = self.question
        if question is not None and question.ends_at:
            seconds_left = question.ends_at - time.monotonic()
            if seconds_left <= 0:
                self._time_is_up()
            else:
                hurry = seconds_left <= 10
                self.board.change(self.time_words, f"{clock(math.ceil(seconds_left))} left", ui.ALERT if hurry else ui.INK)
        else:
            self.board.change(self.time_words, f"Time {clock(self.state.elapsed())}", ui.GREY)
        self.later(200, self._tick)
