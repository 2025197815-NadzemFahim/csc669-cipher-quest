# CSC669 Cipher Quest: which game do we keep?

We have two finished versions of our group project game. **Both use exactly the same code:** our own RSA, DES and MD5, the same five stages, levels, questions and scores. Only the story, words, colours and pictures are different.

**We need to choose one to finish and present.** The demo is on 6 January 2027.

| | [Rahsia Tok Wan](rahsia-tok-wan) | [Utusan Melaka](utusan-melaka) |
|---|---|---|
| | ![Rahsia Tok Wan title screen](docs/comparison/01-title-tok-wan.png) | ![Utusan Melaka title screen](docs/comparison/01-title-melaka.png) |
| **You carry** | Tok Wan's secret sambal recipe to the new branch | The Sultan's order to the royal fleet at Muar |
| **Villain** | Mak Cik Bawang from the stall next door | Kapitan Lanun, the pirate captain |
| **RSA is** | The branch's padlock | The Laksamana's chest |
| **DES is** | Pounding in the lesung | Rewriting in secret script |
| **MD5 is** | The taste print | The royal mark |
| **The packet is** | A mangkuk tingkat with three tiers | A tube with three scrolls |
| **Folder** | [`rahsia-tok-wan`](rahsia-tok-wan) | [`utusan-melaka`](utusan-melaka) |

## Play both

You need Python 3.10 or newer and nothing else. Get the repo once:

```
git clone https://github.com/2025197815-NadzemFahim/csc669-cipher-quest.git
cd csc669-cipher-quest
```

Already have it? Run `git pull` instead. Then start either game from the main folder:

```
python rahsia-tok-wan/main.py
python utusan-melaka/main.py
```

Tip: turn **Time attack** off on the level screen for your first try.

## Points to think about

| | Rahsia Tok Wan | Utusan Melaka |
|---|---|---|
| Explaining RSA | An open padlock that anyone can snap shut is the classic picture of a public key | A chest that anyone can shut works too, but is a little less obvious |
| Explaining DES | Pounding feels like mixing, but the bowl looks the same after every round | The scroll shows how the block really changes after every round |
| Explaining MD5 | A taste print is like a fingerprint: it only shows whether something changed | A royal mark sounds like a signature, and MD5 cannot prove who sent something |
| First impression | Warm and funny | Grander and more dramatic |
| "Secret agent" in the brief | A recipe agent, which may need one sentence to explain | A messenger with secret orders fits straight away |
| Different from the Lab 8 spy game | Very different | Closer to it |

## Every screen, side by side

Real screenshots of the same Hard mission, with the same primes and keys in both games. The names, scores and times are samples.

### Choose a level

Chillies or waves show how hard each level is.

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Choose a level in Rahsia Tok Wan](docs/comparison/02-choose-level-tok-wan.png) | ![Choose a level in Utusan Melaka](docs/comparison/02-choose-level-melaka.png) |

### The story

Who sends it, what you carry, and who wants to change it.

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![The story in Rahsia Tok Wan](docs/comparison/03-story-tok-wan.png) | ![The story in Utusan Melaka](docs/comparison/03-story-melaka.png) |

### Stage 1: RSA keys

The primes, `e` and `d` are the same in both.

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Stage 1: RSA keys in Rahsia Tok Wan](docs/comparison/04-stage1-rsa-keys-tok-wan.png) | ![Stage 1: RSA keys in Utusan Melaka](docs/comparison/04-stage1-rsa-keys-melaka.png) |

### Stage 2: DES key and message

Only the message is different.

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Stage 2: DES key and message in Rahsia Tok Wan](docs/comparison/05-stage2-key-and-message-tok-wan.png) | ![Stage 2: DES key and message in Utusan Melaka](docs/comparison/05-stage2-key-and-message-melaka.png) |

### Stage 2: the 16 rounds

The biggest difference. The pestle pounds; the quill rewrites the block on the scroll.

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Stage 2: the 16 rounds in Rahsia Tok Wan](docs/comparison/06-stage2-16-rounds-tok-wan.png) | ![Stage 2: the 16 rounds in Utusan Melaka](docs/comparison/06-stage2-16-rounds-melaka.png) |

### Stage 3: lock the DES key

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Stage 3: lock the DES key in Rahsia Tok Wan](docs/comparison/07-stage3-lock-the-key-tok-wan.png) | ![Stage 3: lock the DES key in Utusan Melaka](docs/comparison/07-stage3-lock-the-key-melaka.png) |

### Stage 4: MD5

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Stage 4: MD5 in Rahsia Tok Wan](docs/comparison/08-stage4-md5-tok-wan.png) | ![Stage 4: MD5 in Utusan Melaka](docs/comparison/08-stage4-md5-melaka.png) |

### Stage 5: a fake is caught

On Hard only one digit changed: 9 spoons of salt, or 90 ships.

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Stage 5: a fake is caught in Rahsia Tok Wan](docs/comparison/09-stage5-real-or-fake-tok-wan.png) | ![Stage 5: a fake is caught in Utusan Melaka](docs/comparison/09-stage5-real-or-fake-melaka.png) |

### Good ending

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Good ending in Rahsia Tok Wan](docs/comparison/10-good-ending-tok-wan.png) | ![Good ending in Utusan Melaka](docs/comparison/10-good-ending-melaka.png) |

### Bad ending

Too much salt in the sambal, or too many ships in the harbour.

| Rahsia Tok Wan | Utusan Melaka |
|---|---|
| ![Bad ending in Rahsia Tok Wan](docs/comparison/11-bad-ending-tok-wan.png) | ![Bad ending in Utusan Melaka](docs/comparison/11-bad-ending-melaka.png) |

## When we have chosen

Delete the folder we do not want, and push:

```
git rm -r <the folder we do not want>
git commit -m "Keep one game"
git push
```

The other game does not need any change, because each folder works on its own.

## Who does what

| Member | Owns | Also builds |
|---|---|---|
| Member 1 | DES (Stage 2, DES decryption, CBC mode) | DES report section |
| Member 2 | RSA (Stages 1 and 3) | Game engine: menu, difficulty, timer, scoring, leaderboard; flowchart |
| Member 3 | MD5 (Stage 4) | Stage 5 verification and tampering; compiles the report |

DES, RSA and MD5 must be our own code. Crypto libraries are only allowed in `tests/` to check our results.

## What is in this repo

```
csc669-cipher-quest/
├── rahsia-tok-wan/              GAME 1, complete: code, pictures, tests and its own README
├── utusan-melaka/               GAME 2, complete: code, pictures, tests and its own README
│
└── docs/                        EVERYTHING FOR THE REPORT AND THE DEMO
    ├── Project 20264.pdf        The lecturer's brief
    ├── cipher-quest-plan.html   Our plan and task split (download it and open it in a browser)
    ├── comparison/              The screenshots on this page
    ├── report/                  Report drafts, flowchart, worked example, reflection
    ├── screenshots/             Screenshots of the final game for the report
    └── slides/                  Presentation slides for the demo
```

The two game folders are the same except for `game/story.py` and `assets/`. **Until we choose, fix a bug in both folders**, or they will slowly become different.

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
- Run the tests before pushing, so you never push something that breaks the game.
