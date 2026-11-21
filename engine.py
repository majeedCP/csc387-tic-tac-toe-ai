"""Small, deterministic full-depth Minimax engine. Python 3.10+."""
from functools import lru_cache

EMPTY = ("",) * 9
LINES = ((0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6))
# Stable tie breaking: center, corners, then edges.
ORDER = (4,0,2,6,8,1,3,5,7)

def outcome(board):
    """Return X, O, draw, or None for a game still in progress."""
    for a,b,c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return "draw" if all(board) else None

def turn(board):
    return "X" if board.count("X") == board.count("O") else "O"

def play(board, index):
    """Apply one legal move without mutating the original tuple."""
    if outcome(board) is not None or index not in range(9) or board[index]:
        raise ValueError("Choose an empty square in an unfinished game.")
    result = list(board)
    result[index] = turn(board)
    return tuple(result)

@lru_cache(maxsize=None)
def value(board):
    """X maximizes and O minimizes. No heuristic cutoff is used."""
    result = outcome(board)
    if result is not None:
        return {"X": 1, "O": -1, "draw": 0}[result]
    scores = [value(play(board, i)) for i in ORDER if not board[i]]
    return max(scores) if turn(board) == "X" else min(scores)

def best_move(board):
    """Return an optimal legal index, or None after a terminal state."""
    if outcome(board) is not None:
        return None
    moves = [i for i in ORDER if not board[i]]
    choose = max if turn(board) == "X" else min
    return choose(moves, key=lambda i: value(play(board, i)))
