# CSC669 Cipher Quest

Group project for CSC669 Cryptography Algorithm: an interactive secret-agent game that uses our own implementations of **DES**, **RSA** and **MD5** to encrypt, deliver and verify a message.

- Brief: [`Project 20264.pdf`](Project%2020264.pdf)
- Demo: 6 January 2027 (online)
- Plan and task split: [`cipher-quest-plan.html`](cipher-quest-plan.html) (open it in a browser)

## Who does what

| Member | Owns | Also builds |
|---|---|---|
| Member 1 | DES (Stage 2, DES decryption, CBC mode) | DES report section |
| Member 2 | RSA (Stages 1 and 3) | Game shell: menu, difficulty, timer, scoring, leaderboard; flowchart |
| Member 3 | MD5 (Stage 4) | Stage 5 verification and tampering; compiles the report |

DES, RSA and MD5 must be our own code. Crypto libraries are only for checking results.

## Working together

1. Clone once:
   ```
   git clone https://github.com/2025197815-NadzemFahim/csc669-cipher-quest.git
   ```
2. Before you start work, get everyone's latest changes:
   ```
   git pull
   ```
3. After a change, save and share it:
   ```
   git add .
   git commit -m "Short description of what you changed"
   git push
   ```

Pull often, and try to keep to your own files so changes don't clash.
