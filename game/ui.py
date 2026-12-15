"""
Shared screen helpers so every stage looks and behaves the same.
Owner: Member 2. Anyone may add a helper; tell the group when you do.
"""

import time

WIDTH = 60


def title(text: str) -> None:
    """Big heading for a new screen or stage."""
    print()
    print("=" * WIDTH)
    print(f"  {text}")
    print("=" * WIDTH)


def say(text: str = "") -> None:
    """Normal line of story or instructions."""
    print(text)


def show(label: str, value) -> None:
    """One labelled value, lined up with the others."""
    print(f"  {label:<26} {value}")


def ask(prompt: str) -> str:
    """Ask for free text."""
    return input(f"> {prompt} ").strip()


def ask_choice(prompt: str, options: list[str]) -> str:
    """Ask until the answer matches one of the options (case-insensitive)."""
    lookup = {o.lower(): o for o in options}
    while True:
        answer = ask(prompt).lower()
        if answer in lookup:
            return lookup[answer]
        say(f"  Please type one of: {', '.join(options)}")


def ask_yes_no(prompt: str) -> bool:
    return ask_choice(f"{prompt} [Y/N]", ["Y", "N"]) == "Y"


def timed_ask(prompt: str) -> tuple[str, float]:
    """Ask for text and also return how many seconds the player took (for time attack)."""
    start = time.time()
    answer = ask(prompt)
    return answer, time.time() - start


def step(state, label: str, value) -> None:
    """Show an intermediate value, only when the step view is on."""
    if state.step_view:
        show(label, value)


def hint(state, text: str) -> None:
    """Show a hint for a challenge, only when the step view is on."""
    if state.step_view:
        say(f"  Hint: {text}")


def show_trace(state, trace: list) -> None:
    """Print a trace list of (label, value) pairs from an algorithm, when the step view is on."""
    for label, value in trace:
        step(state, label, value)
