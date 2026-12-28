"""
Rahsia Tok Wan ("Tok Wan's Secret").
Owner: Member 2

Tok Wan's sambal recipe must reach the new branch. Mak Cik Bawang runs the stall next door
and changes the recipe whenever she can. The player is the recipe agent who protects it.

    RSA = the branch's padlock     DES = pounding in the lesung     MD5 = the taste print
"""

GAME_NAME = "Rahsia Tok Wan"

COLOURS = {
    "back": "#1f5a35",        # banana leaf
    "main": "#b3261e",        # sambal: the top bar and the main buttons
    "main_light": "#cf3f36",  # a main button with the mouse over it
    "main_dim": "#d5827c",    # stages not reached yet, on the top bar
    "main_pale": "#f6d3cf",   # small words on the top bar
    "accent": "#f4b942",      # turmeric: everything that is picked or marked
    "accent_light": "#f8cb6e",
}

# ------------------------------------------------------------------ the people

HERO = "Tok Wan"
HERO_SAYS = "This recipe must reach our new branch exactly as I wrote it. I trust only you."

VILLAIN = "Mak Cik Bawang"
VILLAIN_SAYS = "New branch? Hah! One small change and their sambal is finished!"

STORY_TITLE = "The secret recipe"
PLAYER_JOB = ("carry the recipe in this mangkuk tingkat. Its three tiers hold the hidden recipe, "
              "the locked key and the taste print.")
START = "Tok Wan's stall"
FINISH = "The new branch"

RIGHT = "Betul!"
WRONG = "Alamak!"

# ------------------------------------------------------------- the level screen

LEVEL_NAMES = {"Easy": "Kurang pedas", "Medium": "Pedas", "Hard": "Pedas gila"}
MESSAGE_LABEL = "Recipe to send"

# The message already typed in for the player. They can change it.
SAMPLE_MESSAGES = {
    "Easy": "SAMBAL",
    "Medium": "2 cawan cili, 1 inci belacan",
    "Hard": "1 sudu garam, 2 cawan cili",
}

HOW_TO_PLAY = [
    "Make the branch's padlock: pick two primes and e, and get the private key d.",
    "Pound the recipe for 16 rounds until nobody can read it.",
    "Lock the DES key inside the padlock, then open it with d.",
    "Taste the recipe. One changed letter gives a completely different digest.",
    "You are at the new branch. Open each delivery and catch Mak Cik Bawang's fakes.",
]

# ------------------------------------------------------------------- the stages

STAGE_1 = {
    "title": "Make the padlock",
    "start": "The new branch needs a padlock. Its secret is two prime numbers. Which two of these six are prime?",
    "lock": "The padlock",
    "primes right": "Two good primes! Multiplied together they make n, the body of the padlock. Now pick e.",
    "keys": "The branch's two keys",
    "private": "Private key (n, d): only the branch can open",
    "ready": "The padlock is ready! Write down your private key d. You will need it in Stage 3.",
}

STAGE_2A = {
    "title": "Write the recipe",
    "next": "Pound it",
    "message": "The recipe to hide",
    "start": "Now the recipe itself. Keep this line or write your own. "
             "DES cuts it into blocks of 8 characters, which is 64 bits.",
}

STAGE_2B = {
    "title": "Pound it 16 times",
    "round": "Every pound is one DES round.",
    "button": "Pound!",
    "start": "Time to pound! In every round the right half is expanded, mixed with a subkey, squeezed through "
             "the S-boxes and shuffled.",
    "question": "One question before it leaves the lesung. Find the row and the column, then read the number "
                "in the table.",
}
# How the pestle moves in one round: up, then down again.
TOOL_MOVES = [(0, -9)] * 4 + [(0, 9)] * 4
TOOL_SHOWS_BLOCK = False

STAGE_3 = {
    "title": "Lock the key",
    "lock": "The branch's padlock",
    "start": "The branch needs your DES key to read the recipe. Never send a key in the open: "
             "lock every byte with the branch's padlock.",
    "wait": "First lock the key. Then you play the branch and open it again.",
    "open": "Now you are the branch. Type the private key d you wrote down in Stage 1.",
    "wrong": "does not open the padlock. Check the number you wrote down.",
}

STAGE_4 = {
    "title": "Take the taste print",
    "digest": "Taste print: MD5 digest, 128 bits",
    "button": "Taste it",
    "wait": "Taste the real recipe first.",
    "start": "Before it leaves, take its taste print. MD5 turns any recipe into 128 bits. "
             "The branch will use them to spot a fake.",
    "same": "32 hex characters. The same recipe always gives the same digest.",
    "again": "Taste again",
    "swap": "Now copy Mak Cik Bawang: swap just one character of the recipe, then taste again.",
    "pack": "Pack the mangkuk tingkat",
    "pack wait": "The packet is packed after your taste test.",
}

STAGE_5 = {
    "title": "Real or fake?",
    "start": "You are at the new branch now. Open the mangkuk tingkat in order: 1, 2, 3.",
    "step 2": "2  DES: reveal the recipe",
    "step 3": "3  MD5: taste it again",
    "message": "The recipe says",
    "compare": "Compare the two taste prints",
    "make": "Digest you make from this recipe",
    "question": "Is this Tok Wan's real recipe?",
    "same": "Same digests mean the same recipe.",
    "decide": "Compare the two digests. Is this the real recipe, or did somebody change it?",
    "fake": "The digests are different, so this recipe is a fake!",
    "real": "The digests match, so it was the real recipe.",
}

# --------------------------------------------------------------- the last screen

# (heading, words)
ENDINGS = {
    "good": ("Mission complete!", "The branch cooks the real sambal, and Tok Wan is proud of you."),
    "fooled": ("Mak Cik Bawang got through!", "You let a changed recipe in. The whole branch tastes of salt."),
    "wasted": ("The real recipe is gone!", "You threw away a recipe that was fine. The branch has nothing to cook."),
}
