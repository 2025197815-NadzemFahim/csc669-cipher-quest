"""
Game engine: welcome screen, difficulty, runs the five stages, final score.
Owner: Member 2

Still to build here:
- Our own game name, theme and storyline (replace GAME_NAME and the story lines).
- Time attack: use ui.timed_ask in challenges and compare with the time_limit setting.
- Leaderboard at the end (game/leaderboard.py).
"""

from game import leaderboard, ui
from game.settings import DIFFICULTIES
from game.stages import (
    stage1_rsa_keygen,
    stage2_des_encrypt,
    stage3_key_exchange,
    stage4_md5_hash,
    stage5_verify,
)
from game.state import GameState

GAME_NAME = "Cipher Quest"  # TODO: our own game name

STAGES = [
    ("Stage 1: RSA Key Generation", stage1_rsa_keygen.run),
    ("Stage 2: DES Encryption", stage2_des_encrypt.run),
    ("Stage 3: Key Exchange", stage3_key_exchange.run),
    ("Stage 4: MD5 Hashing", stage4_md5_hash.run),
    ("Stage 5: Verify the Packet", stage5_verify.run),
]


def run_game() -> None:
    ui.title(f"Welcome to {GAME_NAME}!")
    state = GameState()
    state.agent_name = ui.ask("Enter your agent name:") or "Agent"
    state.difficulty = ui.ask_choice(
        "Choose your difficulty level [Easy / Medium / Hard]:", list(DIFFICULTIES)
    )
    state.step_view = ui.ask_yes_no("Turn on the step view (intermediate values and hints)?")

    for name, run_stage in STAGES:
        ui.title(name)
        try:
            run_stage(state)
        except NotImplementedError as missing:
            # While we are still building: skip unfinished parts instead of crashing.
            ui.say(f"  Not built yet ({missing}). Skipping this stage.")

    ui.title("Mission complete!")
    ui.show("Agent", state.agent_name)
    ui.show("Score", state.score)
    ui.show("Time", f"{state.elapsed():.0f} seconds")

    try:
        leaderboard.add_entry(state.agent_name, state.difficulty, state.score, state.elapsed())
        leaderboard.show_top()
    except NotImplementedError:
        ui.say("  Leaderboard not built yet.")
