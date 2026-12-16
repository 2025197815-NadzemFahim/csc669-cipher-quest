# CSC669 Cipher Quest

Group project for CSC669 Cryptography Algorithm: an interactive secret-agent game that uses our own implementations of **DES**, **RSA** and **MD5** to encrypt, deliver and verify a message.

- Brief: [`docs/Project 20264.pdf`](docs/Project%2020264.pdf)
- Plan and task split: [`docs/cipher-quest-plan.html`](docs/cipher-quest-plan.html) (download it and open it in a browser)
- Demo: 6 January 2027 (online)
- Language: Python 3.10 or newer, text-based (CLI)

## Who does what

Our group of three splits two projects: **Aniq** does the Computer Security group project, and **Adam** and **Nadzem** build this one.

| | Adam | Nadzem |
|---|---|---|
| Algorithms | DES (`des.py`, `des_tables.py`) | RSA (`rsa.py`) and MD5 (`md5.py`) |
| Stages | Stage 2 (DES encryption), Stage 5 (tampering, decryption, AUTHENTIC/TAMPERED) | Stage 1 (RSA keys), Stage 3 (key exchange), Stage 4 (MD5, avalanche, packet) |
| Game | CBC mode for Hard, hidden tampering | Game engine: welcome screen, difficulty, time attack, scoring, step view, leaderboard |
| Tests | `test_des.py` | `test_rsa.py`, `test_md5.py` |
| Report | DES section, compiles the final report, screenshots, DES part of the reflection | RSA and MD5 sections, flowchart of the 5 stages, steps to run, MD5 part of the reflection |
| Demo | Explains DES and Stage 5 | Explains RSA, MD5 and the game engine |

Why it's fair: DES is the hardest algorithm, so Adam's other work is Stage 5 and compiling the report. RSA is the easiest, so Nadzem also takes MD5 and the game engine.

DES, RSA and MD5 must be our own code. Crypto libraries are only allowed in `tests/` to check our results.

The brief says every group member must attend the demo and explain the code they developed. Check with the lecturer how Aniq should be presented for this project.

## Project structure

```
csc669-cipher-quest/
├── main.py                      Starts the game: python main.py
├── requirements.txt             Libraries for the tests only (pycryptodome)
│
├── algorithms/                  OUR OWN DES, RSA AND MD5. No crypto libraries in here.
│   ├── des.py                   Adam: key schedule, Feistel rounds, ECB/CBC, padding
│   ├── des_tables.py            Adam: PC-1, PC-2, IP, FP, E, P, S-boxes, shifts
│   ├── rsa.py                   Nadzem: primes, gcd, Extended Euclidean, mod_pow, keys
│   └── md5.py                   Nadzem: padding, 4 rounds, digest, bit counting
│
├── game/                        THE GAME: screens, rules and scoring
│   ├── engine.py                Nadzem: welcome screen, difficulty, runs the 5 stages
│   ├── state.py                 Shared data passed from stage to stage (agree changes together)
│   ├── settings.py              Nadzem: Easy / Medium / Hard settings and points
│   ├── ui.py                    Shared helpers for printing and asking questions
│   ├── leaderboard.py           Nadzem: highest scores and fastest players
│   └── stages/                  ONE FILE PER STAGE, each with a run(state) function
│       ├── stage1_rsa_keygen.py     Nadzem
│       ├── stage2_des_encrypt.py    Adam
│       ├── stage3_key_exchange.py   Nadzem
│       ├── stage4_md5_hash.py       Nadzem
│       └── stage5_verify.py         Adam
│
├── tests/                       CHECKS that our algorithms give correct answers
│   ├── test_des.py              Adam: known DES example + pycryptodome
│   ├── test_rsa.py              Nadzem: textbook RSA example + pow()
│   └── test_md5.py              Nadzem: compared with hashlib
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
