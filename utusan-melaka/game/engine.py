"""
The game engine: it opens the window and moves the player from screen to screen.
Owner: Member 2

    Title -> Level -> Story -> Stage 1 -> Stage 2 (message, then 16 rounds)
          -> Stage 3 -> Stage 4 -> Stage 5 -> Result -> Title
"""

import tkinter as tk
from tkinter import messagebox

from game import story, ui
from game.menus import ResultScreen, StoryScreen, TitleScreen
from game.stages.stage1_rsa_keygen import KeyStage
from game.stages.stage2_des_encrypt import MessageStage, RoundsStage
from game.stages.stage3_key_exchange import KeyExchangeStage
from game.stages.stage4_md5_hash import DigestStage
from game.stages.stage5_verify import VerifyStage
from game.state import GameState

# A mission visits these screens in this order.
MISSION = [
    StoryScreen,
    KeyStage,
    MessageStage,
    RoundsStage,
    KeyExchangeStage,
    DigestStage,
    VerifyStage,
    ResultScreen,
]


class Game:
    """The window. It always shows one screen, and it owns the GameState."""

    def __init__(self, root: tk.Tk, percent: int | None = None):
        self.root = root
        self.board = ui.Board(root, story.COLOURS, percent)
        self.state = GameState()
        self.last_name = ""
        self.screen = None
        self.place = None  # position in MISSION, or None outside a mission

        root.title(story.GAME_NAME)
        root.resizable(False, False)
        self.icon = tk.PhotoImage(master=root, file=str(ui.ASSETS / "100" / "icon.png"))
        root.iconphoto(True, self.icon)
        root.bind("<Escape>", lambda event: self.leave_mission())
        root.protocol("WM_DELETE_WINDOW", self.quit)  # the X in the corner of the window
        self.show(TitleScreen)

    def show(self, screen_class) -> None:
        """Close the current screen and draw another one."""
        if self.screen is not None:
            self.screen.close()
        self.board.clear()
        self.root.focus_set()
        if screen_class is TitleScreen:
            self.place = None
        self.screen = screen_class(self)
        self.screen.draw()

    def new_mission(self, agent_name: str) -> None:
        """Start with a clean state, but keep the level and the switches from last time."""
        old = self.state
        self.last_name = agent_name
        self.state = GameState(agent_name=agent_name, difficulty=old.difficulty,
                               time_attack=old.time_attack, step_view=old.step_view)

    def start_mission(self) -> None:
        self.place = 0
        self.show(MISSION[0])

    def next(self) -> None:
        """Go to the next screen of the mission. The clock starts with Stage 1."""
        self.place += 1
        if MISSION[self.place] is KeyStage:
            self.state.start_clock()
        self.show(MISSION[self.place])

    def leave_mission(self) -> None:
        """Esc closes the "All steps" page. Anywhere else in a mission it goes back to the title, after asking."""
        if getattr(self.screen, "steps_page", None):
            self.screen.close_steps()
            return
        if self.place is None or isinstance(self.screen, ResultScreen):
            return
        if messagebox.askyesno("Leave the mission?", "Your score for this mission will be lost.", parent=self.root):
            self.show(TitleScreen)

    def quit(self) -> None:
        self.screen.close()  # stop its clock and animations first
        self.root.destroy()


def centre(root: tk.Tk) -> None:
    """Put the window in the middle of the screen, a little above the taskbar."""
    root.update_idletasks()
    x = (root.winfo_screenwidth() - root.winfo_width()) // 2
    y = (root.winfo_screenheight() - root.winfo_height()) // 2 - 40
    root.geometry(f"+{max(0, x)}+{max(0, y)}")


def run_game() -> None:
    ui.use_real_pixels()
    root = tk.Tk()
    Game(root)
    centre(root)
    root.mainloop()
