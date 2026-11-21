"""Tests of scoring, move snapshots and factual explanation categories."""
import json
from pathlib import Path
import unittest
from engine import EMPTY, best_move, outcome, play, turn, value
from session import Session, explain_move, winning_cells
from test_engine import reachable

class SessionTests(unittest.TestCase):
    def test_round_scores_once_and_keep_across_rounds(self):
        s = Session()
        # Legal terminal fixtures test each score category and both human sides.
        for human, board, key in [
            ("X", ("X","X","X","O","O","","","",""), "human"),
            ("X", ("X","X","","O","O","O","X","",""), "ai"),
            ("O", ("X","X","X","O","O","","","",""), "ai"),
            ("O", ("X","O","X","X","O","O","O","X","X"), "draw")]:
            before = s.scores.copy()
            s.new_game(human)
            s.board = board
            s.record_result(); s.record_result()
            expected = before.copy(); expected[key] += 1
            self.assertEqual(s.scores, expected)
        keep = s.scores.copy()
        s.new_game("X")
        self.assertEqual(s.scores, keep)
        self.assertIsNone(s.last_ai_move)

    def test_reset_scores_does_not_recount_finished_board(self):
        s = Session()
        s.board = ("X","X","X","O","O","","","",""")
        s.record_result()
        s.reset_scores(); s.record_result()
        self.assertEqual(s.scores, dict(human=0, ai=0, draw=0))
        s.new_game()
        s.board = ("X","X","X","O","O","","","",""")
        s.record_result()
        self.assertEqual(s.scores['human'], 1)

    def test_ai_snapshot_and_new_round_clear(self):
        s = Session()
        self.assertFalse(s.ai_move())
        s.human_move(0)
        before = s.board
        self.assertTrue(s.ai_move())
        self.assertEqual(s.last_ai_move.before, before)
        self.assertEqual(s.board, play(before, s.last_ai_move.move))
        self.assertFalse(s.ai_move())
        s.new_game("O")
        self.assertIsNone(s.last_ai_move)
        self.assertTrue(s.ai_move())
        self.assertEqual(s.last_ai_move.before, EMPTY)

    def test_tactical_explanations(self):
        win = explain_move(("X","X","","O","O","","","",""), 2)
        self.assertEqual((win.category, win.score), ("win", 1))
        block = explain_move(("X","X","","","O","","","",""), 2)
        self.assertEqual(block.category, "block")
        opening = explain_move(EMPTY, 4)
        self.assertEqual(opening.score, 0)
        self.assertIn('a draw can be guaranteed', opening.text)
        self.assertNotIn('a win can be forced', opening.text)
        # Blocking one of two threats cannot be described as removing the danger.
        losing = ("X","X","","X","O","","","O","")
        reason = explain_move(losing, 2)
        self.assertEqual(reason.category, "minimax")
        self.assertEqual(reason.score, -1)
        self.assertIn('a perfect opponent can force a win', reason.text)

    def test_all_optimal_explanations_match_independent_tactics(self):
        for b in reachable():
            if outcome(b) is not None:
                continue
            move = best_move(b)
            e = explain_move(b, move)
            after = play(b, move)
            self.assertEqual(e.score, value(after) * (1 if turn(b) == "X" else -1))
            opponent = "O" if turn(b) == "X" else "X"
            def threat(board, i):
                child = list(board); child[i] = opponent
                return outcome(tuple(child)) == opponent
            if e.category == "win":
                self.assertEqual(outcome(after), turn(b))
            elif e.category == "block":
                self.assertTrue(threat(b, move))
                self.assertFalse(any(threat(after, i) for i in range(9) if not after[i]))

    def test_winning_highlights(self):
        self.assertEqual(winning_cells(("X","X","X","O","O","","","","")), {0,1,2})
        self.assertEqual(winning_cells(("X","O","X","O","X","O","X","O","X")), {0,2,4,6,8})
        self.assertFalse(winning_cells(("X","O","X","X","O","O","O","X","X")))

    def test_real_round_records_once_and_stops(self):
        s = Session()
        while outcome(s.board) is None:
            if turn(s.board) == s.human:
                s.human_move(best_move(s.board))
            else:
                s.ai_move()
        self.assertEqual(s.scores, dict(human=0, ai=0, draw=1))
        self.assertFalse(s.ai_move())
        self.assertFalse(s.human_move(0))
        s.record_result()
        self.assertEqual(s.scores['draw'], 1)

if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SessionTests))
    Path('session_evaluation.json').write_text(json.dumps({
        'tests_run': result.testsRun, 'passed': result.wasSuccessful(),
        'explanation_states_checked': sum(outcome(b) is None for b in reachable())
    }, indent=2), encoding='utf-8')
    raise SystemExit(not result.wasSuccessful())
