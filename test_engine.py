"""Independent rule oracle and exhaustive policy verification."""
import json
import unittest
from pathlib import Path
from engine import EMPTY, best_move, outcome, play, turn, value

def oracle(b):
    # Independent row/column/diagonal construction, separate from engine LINES.
    rows = [b[i:i+3] for i in (0,3,6)]
    cols = [b[i::3] for i in range(3)]
    for line in rows + cols + [b[0::4], b[2:7:2]]:
        if line[0] and len(set(line)) == 1:
            return line[0]
    return "draw" if all(b) else None

def reachable(b=EMPTY, seen=None):
    if seen is None:
        seen = set()
    if b in seen:
        return seen
    seen.add(b)
    if oracle(b) is None:
        mark = "X" if b.count("X") == b.count("O") else "O"
        for i in range(9):
            if not b[i]:
                child = list(b); child[i] = mark
                reachable(tuple(child), seen)
    return seen

def policy_paths(ai, b=EMPTY):
    result = oracle(b)
    if result:
        return {"X": int(result == "X"), "O": int(result == "O"), "draw": int(result == "draw")}
    moves = [best_move(b)] if turn(b) == ai else [i for i in range(9) if not b[i]]
    totals = dict(X=0, O=0, draw=0)
    for move in moves:
        for key, count in policy_paths(ai, play(b, move)).items():
            totals[key] += count
    return totals

class EngineTests(unittest.TestCase):
    def test_all_reachable_rules_and_choices(self):
        states = reachable()
        self.assertEqual(len(states), 5478)
        for b in states:
            self.assertEqual(outcome(b), oracle(b))
            move = best_move(b)
            if oracle(b):
                self.assertIsNone(move)
            else:
                self.assertFalse(b[move])
                self.assertEqual(value(play(b, move)), value(b))

    def test_win_and_block(self):
        self.assertEqual(best_move(("X","X","","O","O","","","","")), 2)
        self.assertEqual(best_move(("X","X","","","O","","","","")), 2)

    def test_illegal_moves(self):
        with self.assertRaises(ValueError): play(EMPTY, 9)
        with self.assertRaises(ValueError): play(play(EMPTY, 0), 0)
        with self.assertRaises(ValueError): play(("X","X","X","O","O","","","",""), 5)

    def test_no_loss(self):
        for ai in ("X", "O"):
            totals = policy_paths(ai)
            self.assertEqual(totals["O" if ai == "X" else "X"], 0)

    def test_perfect_self_play(self):
        b = EMPTY
        while oracle(b) is None: b = play(b, best_move(b))
        self.assertEqual(oracle(b), "draw")

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(EngineTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    evidence = {"tests_run": result.testsRun, "passed": result.wasSuccessful(),
                "reachable_states": len(reachable()),
                "AI_X": policy_paths("X"), "AI_O": policy_paths("O"),
                "method": "All opponent move sequences against the deterministic AI policy; paths are not unique states or random trials."}
    Path("evaluation.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    raise SystemExit(not result.wasSuccessful())
