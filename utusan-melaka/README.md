# Utusan Melaka

One of our two versions of the CSC669 "Cipher Quest" game. The other one is [Rahsia Tok Wan](../rahsia-tok-wan). [Compare them here](../README.md).

![The title screen](../docs/comparison/01-title-melaka.png)

In old Melaka, the Sultan's order must reach the royal fleet at Muar. Kapitan Lanun and his pirates try to change it on the way. You are the **royal agent**: hide the order, lock the key, press the royal mark, and catch the fakes on the Laksamana's ship.

| RSA | DES | MD5 |
|---|---|---|
| The Laksamana's chest: anyone can shut it, only the Laksamana can open it | Rewriting the order in secret script, 16 times | The royal mark: change one letter and the whole mark changes |

## Run the game

From the main folder of the repo:

```
cd utusan-melaka
python main.py
```

You need Python 3.10 or newer and nothing else. The window uses Tkinter, which comes with Python. (On Linux it may need `sudo apt install python3-tk`.)

## How the game follows the brief

| In the brief | In the game | Code |
|---|---|---|
| Stage 1: RSA key generation | Pick two primes from six random numbers, pick `e`, and get `d`. This makes the Laksamana's chest. | `stage1_rsa_keygen.py`, `rsa.py` |
| Stage 2: DES key and encryption | Random key or 8 characters, 16 subkeys, message in blocks and in binary. Each rewrite of the scroll is one round, then an S-box question. | `stage2_des_encrypt.py`, `des.py` |
| Stage 3: Key exchange | Lock the 8 bytes of the DES key with the public key, then type `d` to open them | `stage3_key_exchange.py`, `rsa.py` |
| Stage 4: MD5 hashing | Padding, A B C D after each round, the avalanche challenge, and packing the packet in a scroll tube | `stage4_md5_hash.py`, `md5.py` |
| Stage 5: Verification | Two or three deliveries. Open each one with RSA, DES and MD5, then decide AUTHENTIC or TAMPERED. | `stage5_verify.py`, all three |
| Time attack | A countdown for every question. It can be switched off. | `screen.py` |
| Difficulty levels | Easy, Medium and Hard | `settings.py` |
| Step view and hints | A line with the current calculation, an "All steps" page with every value, and a hint for every question | `screen.py`, `ui.py` |
| Leaderboard | Highest score and fastest player for each level | `leaderboard.py` |

**Points:** +10 for a right answer, −5 for a wrong answer or running out of time, −2 for the first look at a hint.

**How Kapitan Lanun cheats:** on Easy and Medium, one byte of the ciphertext is changed, so one block turns into nonsense. On Hard, one byte of the IV is changed. In CBC mode that changes exactly one letter of the first block and nothing else, so `Hantar 10 kapal` becomes `Hantar 90 kapal` and the order still looks real. Only the MD5 digest gives it away.

## What is in this folder

```
utusan-melaka/
├── main.py                      Starts the game
├── requirements.txt             Library for one extra DES test (pycryptodome)
│
├── algorithms/                  OUR OWN DES, RSA AND MD5. No crypto libraries in here.
│   ├── des.py                   Member 1: key schedule, Feistel rounds, ECB/CBC, padding
│   ├── des_tables.py            Member 1: PC-1, PC-2, IP, FP, E, P, S-boxes, shifts
│   ├── rsa.py                   Member 2: primes, gcd, Extended Euclidean, mod_pow, keys
│   └── md5.py                   Member 3: padding, 4 rounds, digest, bit counting
│
├── game/                        THE GAME: window, screens, rules and scoring
│   ├── story.py                 Member 2: every name, sentence, colour and sample message
│   ├── settings.py              Member 2: Easy / Medium / Hard settings and points
│   ├── engine.py                Member 2: opens the window and moves from screen to screen
│   ├── menus.py                 Member 2: title, levels, story, how to play, leaderboard, result
│   ├── screen.py                Member 2: what every stage shares: clock, points, hint, step view
│   ├── leaderboard.py           Member 2: highest scores and fastest players
│   ├── state.py                 Shared data passed from stage to stage (agree changes together)
│   ├── ui.py                    Shared drawing tools: panels, buttons, text boxes, pictures
│   └── stages/                  ONE FILE PER STAGE of the brief
│       ├── stage1_rsa_keygen.py     Member 2
│       ├── stage2_des_encrypt.py    Member 1
│       ├── stage3_key_exchange.py   Member 2
│       ├── stage4_md5_hash.py       Member 3
│       └── stage5_verify.py         Member 3
│
├── assets/                      THE DRAWINGS, saved once for each window size
│   └── source/                  The drawings as editable shapes, and the script that saves them
│
├── tests/                       CHECKS that everything gives correct answers
│   ├── test_des.py              Member 1: known example, OpenSSL and pycryptodome
│   ├── test_rsa.py              Member 2: textbook RSA example and pow()
│   ├── test_md5.py              Member 3: compared with hashlib
│   └── test_game.py             Member 2: fair questions, tampering, leaderboard, whole missions
│
└── data/                        Your saved scores (leaderboard.json). Not uploaded to GitHub.
```

## How the pieces connect

1. `main.py` starts `game/engine.py`, which opens the window and shows one screen at a time:
   Title → Level → Story → Stages 1 to 5 → Result.
2. Every screen shares one `GameState` (in `game/state.py`). For example, Stage 1 saves `n`, `e` and `d`, and Stage 3 reads them to lock the DES key.
3. A stage asks a question with `ask(...)`, then calls `right(...)` or `wrong(...)`. The clock, points, hint and running out of time are handled in `game/screen.py`.
4. Stage 4 builds the packet (DES ciphertext + RSA-locked key + MD5 digest, and the IV on Hard), and Stage 5 checks it.
5. Algorithms that take a `trace` list record their intermediate values in it. The step view and the "All steps" page show them.

## Change things

- **Levels and points:** `game/settings.py`
- **Names, sentences, colours and sample messages:** `game/story.py`
- **Pictures:** edit the shapes in `assets/source/art.html`, then run `python assets/source/make_art.py` (this needs Chrome or Edge, and `pip install pillow`)

## Run the tests

```
cd utusan-melaka
python -m unittest -v
```

`test_game.py` plays whole missions by itself in a hidden window. One DES test is skipped unless you run `pip install -r requirements.txt`.
