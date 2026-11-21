<div align="center">

# Tic Tac Toe AI

**A classic game with an optimal opponent.**

Python 3.10+ · Tkinter · Full-depth Minimax

<img src="docs/game-preview.png" alt="The Saudi-inspired Tic Tac Toe interface showing a highlighted winning row, session scores and the reason for the AI's last move" width="390">

An offline game in deep green, warm ivory and gold, with subtle Najdi-inspired geometry.

</div>

## Quick start

Install **Python 3.10 or later with Tcl/Tk support**, then download and extract this repository using **Code → Download ZIP**.

**Windows:** double-click `Play.bat` in the extracted folder.

**From a terminal:** open that folder and run:

```bash
python app.py
```

No pip packages, API keys or network connection are required to play. A graphical desktop is necessary. On Linux, you may need your system's `python3-tk` package. If the Windows launcher cannot find Python, install it with Tcl/Tk support and the Python launcher, then try again.

## What you can do

| Feature | How it works |
| --- | --- |
| Choose your side | Play X to start, or O to let the AI open. |
| See the result | Completed winning lines are highlighted and the round result is shown. |
| Track the session | Human wins, AI wins and draws stay across New game and side changes. Reset scores clears them. |
| Understand a move | **Why this move?** explains the AI's last move using its saved board snapshot. |
| Use the keyboard | Navigate with Tab and activate a square or button with Space. |

X starts. Three matching marks in a row, column or diagonal win. Session scores are held in memory and clear when the program closes.

Move explanations identify an immediate win, removal of an immediate winning threat, or the computed result against perfect play. A guaranteed draw is never described as a forced win. The explanation clears at the start of each round.

## Tests and verification

AI tools were used to assist with testing.

```bash
python test_engine.py
python test_session.py
```

| Check | Verified coverage |
| --- | --- |
| Automated test methods | 12 across two suites |
| Legal reachable boards | 5,478 |
| Nonterminal boards checked for explanation consistency | 4,520 |
| AI policy against all opponent continuations | No losses when playing either X or O |
| Perfect self-play | Draw |

Tests also cover illegal moves, score-once behavior, new rounds, score resets, move snapshots and winning highlights. The scripts generate local evaluation JSON files. Continuation checks cover every legal opponent move sequence against the fixed AI policy, not random trials or estimated human win rates.

## How Minimax works

The engine searches legal moves all the way to terminal boards. X maximizes a utility of **+1 for an X win, 0 for a draw and −1 for an O win**. O minimizes that same value. Immutable board tuples allow values to be cached.

Equal-valued moves prefer the center, then corners, then edges. There is no fastest-win preference. A perfect opponent can force a draw, so the agent does not always win.

## Project structure

| File | Responsibility |
| --- | --- |
| `app.py` | Tkinter interface and event handling |
| `engine.py` | Board rules and cached Minimax |
| `session.py` | Round state, scores and factual move explanations |
| `test_engine.py` | Rules, tactical cases and exhaustive no-loss checks |
| `test_session.py` | Scores, resets, snapshots, explanations and highlights |
| `Play.bat` | Windows launcher with startup guidance |

## Scope

This is a small, deterministic 3 × 3 game. It has no training, probabilistic opponent model, difficulty modes, online play or persistent scores. Full-depth search works well at this size; larger games need additional techniques. Automated correctness checks do not establish cross-platform usability or formal accessibility compliance.

Review and understand the implementation and follow applicable course rules before using it for assessment.
