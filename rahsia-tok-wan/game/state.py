"""
Shared game state: the one object every stage reads from and writes to.
Owner: Member 2. Every stage depends on these names, so agree any change with the group.
"""

import time
from dataclasses import dataclass, field

from game.settings import DIFFICULTIES


@dataclass
class GameState:
    # Player and settings
    agent_name: str = "Agent"
    difficulty: str = "Easy"
    time_attack: bool = True        # a time limit for every question
    step_view: bool = True          # show intermediate values while playing

    # Score
    score: int = 0
    answers: list = field(default_factory=list)  # (question, right first time?) for the last screen
    started_at: float = 0.0
    finished_at: float = 0.0

    # Everything the algorithms worked out, for the "All steps" page:
    # a list of (chapter title, [(label, value), ...])
    steps: list = field(default_factory=list)

    # Stage 1: the receiver's RSA keys. Public key (n, e), private key (n, d).
    p: int = 0
    q: int = 0
    n: int = 0
    phi: int = 0
    e: int = 0
    d: int = 0

    # Stage 2: DES
    des_key: bytes = b""
    iv: bytes | None = None         # only used in CBC mode (Hard)
    message: str = ""
    ciphertext: bytes = b""

    # Stage 3: the DES key locked with RSA, one number for each byte
    encrypted_key: list = field(default_factory=list)

    # Stage 4: MD5 digest of the original message
    digest: str = ""

    # Stage 4 builds it, Stage 5 checks it:
    # {"ciphertext": bytes, "iv": bytes | None, "encrypted_key": list[int], "digest": str}
    packet: dict = field(default_factory=dict)

    # Stage 5: which delivery the player is on, and how the story ends:
    # "good", "fooled" (let a fake in) or "wasted" (threw a real one away)
    delivery: int = 0
    ending: str = "good"

    @property
    def level(self) -> dict:
        """The settings for the chosen difficulty."""
        return DIFFICULTIES[self.difficulty]

    def start_clock(self) -> None:
        self.started_at = time.time()
        self.finished_at = 0.0

    def stop_clock(self) -> None:
        self.finished_at = time.time()

    def elapsed(self) -> float:
        """Seconds since the mission started. Stops counting when the mission ends."""
        if not self.started_at:
            return 0.0
        return (self.finished_at or time.time()) - self.started_at


def clock(seconds: float) -> str:
    """Show seconds as minutes and seconds: 75 -> 1:15."""
    seconds = max(0, int(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"
