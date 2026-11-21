# Tic Tac Toe AI

An offline Python Tkinter game with a Saudi-inspired green, ivory and gold interface and full-depth Minimax.

## Run

Install Python 3.10 or later with Tcl/Tk support. No pip packages, credentials or network connection are required.

```text
python app.py
```

On Windows, double-click `Play.bat` after extracting all source files into the same folder. If Python is unavailable, install it with Tcl/Tk support and the Python launcher. On Linux, the system's `python3-tk` package may be required. A graphical desktop is necessary.

Choose X or O. X starts. Click a square or use Tab and Space. Completed winning lines are highlighted. Session scores count human wins, AI wins and draws; New game and side changes keep scores, while Reset scores clears them. Scores are not saved to disk.

Why this move? describes the last AI move from its saved board snapshot: an immediate win, removal of an immediate threat, or the computed result against perfect play. A guaranteed draw is not described as a forced win. Explanations clear each round.

## Test

```text
python test_engine.py
python test_session.py
```

The 12 test methods cover all 5,478 legal reachable boards, all opponent continuations against the deterministic AI policy for both sides, and explanation consistency for 4,520 nonterminal boards. They also cover score-once behavior, round resets, score resets, move snapshots and winning highlights. The scripts generate local evaluation JSON files.

## Implementation

- `engine.py`: immutable board rules and cached full-depth Minimax.
- `session.py`: rounds, scores, factual move explanations and winning cells.
- `app.py`: Tkinter interface.
- `test_engine.py` and `test_session.py`: reproducible tests.

X maximizes utility: +1 for X winning, 0 for a draw and -1 for O winning. O minimizes the same value. Equal-valued moves prefer center, corners, then edges. There is no fastest-win preference, training, probabilistic opponent model or difficulty setting. Full-depth search is appropriate for a small 3 by 3 game, but does not scale to large games without further techniques.

This educational project was developed with AI assistance. Review and understand the implementation and follow applicable course rules before using it for assessment.
