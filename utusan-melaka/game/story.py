"""
Utusan Melaka ("The Melaka Messenger").
Owner: Member 2

In old Melaka, the Sultan's order must reach the royal fleet at Muar. Kapitan Lanun and his
pirates try to change it on the way. The player is the royal agent who carries it.

    RSA = the Laksamana's chest     DES = the secret script     MD5 = the royal mark
"""

GAME_NAME = "Utusan Melaka"

COLOURS = {
    "back": "#0f5c66",        # deep sea
    "main": "#7a1f2b",        # royal maroon: the top bar and the main buttons
    "main_light": "#983543",  # a main button with the mouse over it
    "main_dim": "#b5737c",    # stages not reached yet, on the top bar
    "main_pale": "#f0d5d8",   # small words on the top bar
    "accent": "#f2b705",      # royal gold: everything that is picked or marked
    "accent_light": "#f7ca45",
}

# ------------------------------------------------------------------ the people

HERO = "Bendahara"
HERO_SAYS = "The fleet will do exactly what this order says. Do not let anyone change a word."

VILLAIN = "Kapitan Lanun"
VILLAIN_SAYS = "Har har! One small change, and the Sultan's ships will sail right into my trap!"

STORY_TITLE = "The Sultan's order"
PLAYER_JOB = ("carry the order in this scroll tube. Its three scrolls hold the hidden order, "
              "the locked key and the royal mark.")
START = "Melaka palace"
FINISH = "The royal fleet at Muar"

RIGHT = "Syabas!"
WRONG = "Aduhai!"

# ------------------------------------------------------------- the level screen

LEVEL_NAMES = {"Easy": "Laut tenang", "Medium": "Laut berombak", "Hard": "Ribut besar"}
MESSAGE_LABEL = "Order to send"

# The message already typed in for the player. They can change it.
SAMPLE_MESSAGES = {
    "Easy": "BELAYAR",
    "Medium": "Kapal belayar waktu subuh",
    "Hard": "Hantar 10 kapal ke Muar",
}

HOW_TO_PLAY = [
    "Make the Laksamana's chest: pick two primes and e, and get the private key d.",
    "Rewrite the order in secret script for 16 rounds until nobody can read it.",
    "Lock the DES key inside the chest, then open it with d.",
    "Press the royal mark. One changed letter gives a completely different digest.",
    "You are on the Laksamana's ship. Open each delivery and catch Kapitan Lanun's fakes.",
]

# ------------------------------------------------------------------- the stages

STAGE_1 = {
    "title": "Make the chest",
    "start": "The Laksamana needs a chest that nobody else can open. Its secret is two prime numbers. "
             "Which two of these six are prime?",
    "lock": "The chest",
    "primes right": "Two good primes! Multiplied together they make n, the lock of the chest. Now pick e.",
    "keys": "The Laksamana's two keys",
    "private": "Private key (n, d): only the Laksamana can open",
    "ready": "The chest is ready! Write down your private key d. You will need it in Stage 3.",
}

STAGE_2A = {
    "title": "Write the order",
    "next": "Rewrite it",
    "message": "The order to hide",
    "start": "Now the Sultan's order. Keep this line or write your own. "
             "DES cuts it into blocks of 8 characters, which is 64 bits.",
}

STAGE_2B = {
    "title": "Rewrite it 16 times",
    "round": "Every rewrite is one DES round.",
    "button": "Write!",
    "start": "Dip the quill! In every round the right half is expanded, mixed with a subkey, squeezed through "
             "the S-boxes and shuffled.",
    "question": "One question before the ink dries. Find the row and the column, then read the number "
                "in the table.",
}
# How the quill moves in one round: a wavy line to the right, then back to the start.
TOOL_MOVES = [(11, 3), (11, -3), (11, 3), (11, -3), (-11, 0), (-11, 0), (-11, 0), (-11, 0)]
TOOL_SHOWS_BLOCK = True  # the scroll shows what block 1 looks like after every round

STAGE_3 = {
    "title": "Lock the key",
    "lock": "The Laksamana's chest",
    "start": "The fleet needs your DES key to read the order. Never send a key in the open: "
             "lock every byte in the Laksamana's chest.",
    "wait": "First lock the key. Then you play the Laksamana and open it again.",
    "open": "Now you are the Laksamana. Type the private key d you wrote down in Stage 1.",
    "wrong": "does not open the chest. Check the number you wrote down.",
}

STAGE_4 = {
    "title": "Press the royal mark",
    "digest": "Royal mark: MD5 digest, 128 bits",
    "button": "Press it",
    "wait": "Mark the real order first.",
    "start": "Before it leaves, press the royal mark. MD5 turns any order into 128 bits. "
             "The fleet will use them to spot a fake.",
    "same": "32 hex characters. The same order always gives the same digest.",
    "again": "Press again",
    "swap": "Now copy Kapitan Lanun: swap just one character of the order, then press again.",
    "pack": "Pack the scroll tube",
    "pack wait": "The packet is packed after you test the mark.",
}

STAGE_5 = {
    "title": "Real or fake?",
    "start": "You are on the Laksamana's ship now. Open the scroll tube in order: 1, 2, 3.",
    "step 2": "2  DES: reveal the order",
    "step 3": "3  MD5: press it again",
    "message": "The order says",
    "compare": "Compare the two royal marks",
    "make": "Digest you make from this order",
    "question": "Is this the Sultan's real order?",
    "same": "Same digests mean the same order.",
    "decide": "Compare the two digests. Is this the real order, or did somebody change it?",
    "fake": "The digests are different, so this order is a fake!",
    "real": "The digests match, so it was the real order.",
}

# --------------------------------------------------------------- the last screen

# (heading, words)
ENDINGS = {
    "good": ("Mission complete!", "The fleet sails exactly as the Sultan ordered. Melaka is safe tonight."),
    "fooled": ("Kapitan Lanun got through!", "You let a changed order in. The ships crowd the harbour and nobody can move."),
    "wasted": ("The real order is gone!", "You threw away an order that was fine. The fleet never left the harbour."),
}
