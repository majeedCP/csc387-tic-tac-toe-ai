"""Session results and short, verifiable explanations; independent of Tkinter."""
from dataclasses import dataclass
from engine import EMPTY, LINES, best_move, outcome, play, turn, value

def winning_cells(board):
    """Include every completed winning line, including a double-line finish."""
    return frozenset(i for line in LINES
                     if board[line[0]] and len({board[i] for i in line}) == 1
                     for i in line)

def immediate_wins(board, mark):
    wins = set()
    for i, square in enumerate(board):
        if not square:
            child = list(board)
            child[i] = mark
            if outcome(tuple(child)) == mark:
                wins.add(i)
    return wins

@dataclass(frozen=True)
class MoveExplanation:
    before: tuple
    move: int
    player: str
    category: str
    score: int  # Always from the AI's perspective, not necessarily X's.
    text: str

def explain_move(before, move):
    """Describe observable tactics and the computed minimax value, not thoughts."""
    mark = turn(before)
    after = play(before, move)
    score = value(after) * (1 if mark == "X" else -1)
    location = f"Row {move // 3 + 1}, column {move % 3 + 1}. "
    if outcome(after) == mark:
        category = "win"
        reason = "This move completes three in a row and wins immediately."
    else:
        opponent = "O" if mark == "X" else "X"
        blocked = move in immediate_wins(before, opponent) and not immediate_wins(after, opponent)
        category = "block" if blocked else "minimax"
        result = {1: "a win can be forced against any legal reply",
                  0: "a draw can be guaranteed, but a win cannot be forced",
                  -1: "a perfect opponent can force a win from this position"}[score]
        reason = ("Blocks an immediate winning threat. " if blocked else "")
        reason += "Full-depth Minimax: " + result + "."
    return MoveExplanation(before, move, mark, category, score, location + reason)

class Session:
    """Counts a finished round once; new rounds keep scores for this process."""
    def __init__(self):
        self.scores = dict(human=0, ai=0, draw=0)
        self.new_game("X")

    def new_game(self, human=None):
        if human is not None:
            if human not in ("X", "O"):
                raise ValueError("Choose X or O.")
            self.human = human
        self.board = EMPTY
        self.last_ai_move = None
        self.counted = False

    def record_result(self):
        result = outcome(self.board)
        if result is not None and not self.counted:
            key = "draw" if result == "draw" else "human" if result == self.human else "ai"
            self.scores[key] += 1
            self.counted = True
        return result

    def reset_scores(self):
        # An already finished board remains counted, so refresh cannot recount it.
        self.scores = dict(human=0, ai=0, draw=0)

    def human_move(self, index):
        if outcome(self.board) is not None or turn(self.board) != self.human:
            return False
        self.board = play(self.board, index)
        self.record_result()
        return True

    def ai_move(self):
        if outcome(self.board) is not None or turn(self.board) == self.human:
            return False
        move = best_move(self.board)
        self.last_ai_move = explain_move(self.board, move)
        self.board = play(self.board, move)
        self.record_result()
        return True
