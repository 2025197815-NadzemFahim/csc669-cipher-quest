# CSC669 Cipher Quest

Group project for CSC669 Cryptography Algorithm: an interactive secret-agent game that uses our own implementations of **DES**, **RSA** and **MD5** to encrypt, deliver and verify a message.

- Brief: [`docs/Project 20264.pdf`](docs/Project%2020264.pdf)
- Plan and task split: [`docs/cipher-quest-plan.html`](docs/cipher-quest-plan.html) (download it and open it in a browser)
- Demo: 6 January 2027 (online)
- Language: Python 3.10 or newer, text-based (CLI)

## Who does what

| Member | Owns | Also builds |
|---|---|---|
| Member 1 | DES (Stage 2, DES decryption, CBC mode) | DES report section |
| Member 2 | RSA (Stages 1 and 3) | Game engine: menu, difficulty, timer, scoring, leaderboard; flowchart |
| Member 3 | MD5 (Stage 4) | Stage 5 verification and tampering; compiles the report |

DES, RSA and MD5 must be our own code. Crypto libraries are only allowed in `tests/` to check our results.

## Project structure

```
csc669-cipher-quest/
├── main.py                      Starts the game: python main.py
├── requirements.txt             Libraries for the tests only (pycryptodome)
│
├── algorithms/                  OUR OWN DES, RSA AND MD5. No crypto libraries in here.
│   ├── des.py                   Member 1: key schedule, Feistel rounds, ECB/CBC, padding
│   ├── des_tables.py            Member 1: PC-1, PC-2, IP, FP, E, P, S-boxes, shifts
│   ├── rsa.py                   Member 2: primes, gcd, Extended Euclidean, mod_pow, keys
│   └── md5.py                   Member 3: padding, 4 rounds, digest, bit counting
│
├── game/                        THE GAME: screens, rules and scoring
│   ├── engine.py                Member 2: welcome screen, difficulty, runs the 5 stages
│   ├── state.py                 Shared data passed from stage to stage (agree changes together)
│   ├── settings.py              Member 2: Easy / Medium / Hard settings and points
│   ├── ui.py                    Shared helpers for printing and asking questions
│   ├── leaderboard.py           Member 2: highest scores and fastest players
│   └── stages/                  ONE FILE PER STAGE, each with a run(state) function
│       ├── stage1_rsa_keygen.py     Member 2
│       ├── stage2_des_encrypt.py    Member 1
│       ├── stage3_key_exchange.py   Member 2
│       ├── stage4_md5_hash.py       Member 3
│       └── stage5_verify.py         Member 3
│
├── tests/                       CHECKS that our algorithms give correct answers
│   ├── test_des.py              Member 1: known DES example + pycryptodome
│   ├── test_rsa.py              Member 2: textbook RSA example + pow()
│   └── test_md5.py              Member 3: compared with hashlib
│
├── data/                        Saved game data (leaderboard.json). Not uploaded to GitHub.
│
└── docs/                        EVERYTHING FOR THE REPORT AND THE DEMO
    ├── Project 20264.pdf        The lecturer's brief
    ├── cipher-quest-plan.html   Our plan and task split
    ├── report/                  Report drafts, flowchart, worked example, reflection
    ├── screenshots/             Screenshots of the game for the report
    └── slides/                  Presentation slides for the demo
```

### What each folder is for

- **`algorithms/`** holds the three algorithms as plain functions, with no printing and no game logic. Every function says in its comment what it must do. This is the code the lecturer will read most closely, so comment every step.
- **`game/`** turns the algorithms into a game. The stages call functions from `algorithms/`, ask the player questions through `ui.py`, and award points through `state.add_points(...)`.
- **`game/stages/`** has one file for each of the five stages in the brief. The comment at the top of each file lists exactly what that stage must do, and which `GameState` values it reads and writes.
- **`tests/`** proves our code is right. Each test file compares our answers with a known example or a library. Run it often while you build.
- **`data/`** is where the game saves the leaderboard. Each laptop keeps its own, so test scores never cause merge conflicts.
- **`docs/`** is for everything that is not code: the brief, the plan, report drafts, screenshots and slides.

## How the pieces connect

1. `main.py` starts `game/engine.py`.
2. The engine asks for the agent name and difficulty, then runs Stages 1 to 5 in order.
3. Every stage receives one shared `GameState` (in `game/state.py`). For example, Stage 1 saves `n`, `e` and `d`, and Stage 3 reads them to encrypt the DES key.
4. Stage 4 builds the packet (DES ciphertext + RSA-encrypted key + MD5 digest), and Stage 5 checks it.
5. Algorithms that take a `trace` list record their intermediate values in it. The stages print them with `ui.show_trace(...)` when the step view is on.

Unfinished parts raise `NotImplementedError`. The game skips them with a "Not built yet" message, so you can run `python main.py` at any time and see how far we are.

## Getting started

1. Clone the repo once:
   ```
   git clone https://github.com/2025197815-NadzemFahim/csc669-cipher-quest.git
   cd csc669-cipher-quest
   ```
2. Optional: install the library used to check DES:
   ```
   pip install -r requirements.txt
   ```
3. Run the game:
   ```
   python main.py
   ```
4. Run the tests (they fail until the algorithms are written; that is expected):
   ```
   python -m unittest -v
   ```
   or only your own part, for example:
   ```
   python -m unittest tests.test_des -v
   ```

## Working together with git

1. Before you start work, get everyone's latest changes:
   ```
   git pull
   ```
2. After a change, save and share it:
   ```
   git add .
   git commit -m "Short description of what you changed"
   git push
   ```

Ground rules:
- Pull before you start, and push when a piece works. Small, frequent pushes cause fewer conflicts.
- Edit only the files you own. If you need a change in someone else's file, `state.py` or `ui.py`, tell the group first.
- Run your tests before pushing, so you never push something that breaks the game.
