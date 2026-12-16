"""
Shared game state: the one object every stage reads from and writes to.
Owner: Member 2. Every stage depends on these names, so agree any change with the group.
"""

import time
from dataclasses import dataclass, field

from game import ui


@dataclass
class GameState:
    # Player and settings
    agent_name: str = ""
    difficulty: str = "Easy"
    step_view: bool = True          # show intermediate values and hints
    score: int = 0
    started_at: float = field(default_factory=time.time)

    # Stage 1: RSA keys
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

    # Stage 3: DES key encrypted with RSA
    encrypted_key: list[int] = field(default_factory=list)

    # Stage 4: MD5
    digest: str = ""

    # Stage 4 builds it, Stage 5 checks it:
    # {"ciphertext": bytes, "encrypted_key": list[int], "digest": str, "iv": bytes | None}
    packet: dict = field(default_factory=dict)

    def add_points(self, points: int, reason: str) -> None:
        """Change the score and tell the player why."""
        self.score += points
        sign = "+" if points >= 0 else ""
        ui.say(f"  {sign}{points} points: {reason} (score {self.score})")

    def elapsed(self) -> float:
        """Seconds since the mission started."""
        return time.time() - self.started_at
