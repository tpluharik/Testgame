import importlib.util
import pathlib
import sys
import unittest


MODULE_PATH = pathlib.Path(__file__).parents[1] / "checkers.py"
SPEC = importlib.util.spec_from_file_location("checkers", MODULE_PATH)
checkers = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
sys.modules[SPEC.name] = checkers
SPEC.loader.exec_module(checkers)
CheckersGame = checkers.CheckersGame
choose_ai_move = checkers.choose_ai_move


class CheckersGameTests(unittest.TestCase):
    def test_initial_board_and_turn(self):
        game = CheckersGame()
        self.assertEqual(len(game.board), 24)
        self.assertEqual(game.turn, "r")
        self.assertEqual(len(game.available_moves()), 4)

    def test_regular_move_changes_turn(self):
        game = CheckersGame()
        self.assertTrue(game.move((5, 0), (4, 1)))
        self.assertEqual(game.board[(4, 1)], "r")
        self.assertEqual(game.turn, "b")

    def test_capture_is_mandatory(self):
        game = CheckersGame()
        game.board = {(5, 0): "r", (4, 1): "b", (5, 4): "r"}
        moves = game.available_moves()
        self.assertEqual(list(moves), [(5, 0)])
        self.assertEqual(moves[(5, 0)][0].destination, (3, 2))

    def test_multiple_jump_keeps_turn(self):
        game = CheckersGame()
        game.board = {(5, 0): "r", (4, 1): "b", (2, 3): "b"}
        self.assertTrue(game.move((5, 0), (3, 2)))
        self.assertEqual(game.forced_piece, (3, 2))
        self.assertEqual(game.turn, "r")
        self.assertTrue(game.move((3, 2), (1, 4)))
        self.assertIsNone(game.forced_piece)
        self.assertEqual(game.turn, "b")
        self.assertEqual(game.winner, "r")

    def test_promotion(self):
        game = CheckersGame()
        game.board = {(1, 2): "r", (7, 0): "b"}
        self.assertTrue(game.move((1, 2), (0, 1)))
        self.assertEqual(game.board[(0, 1)], "R")

    def test_blocked_player_loses(self):
        game = CheckersGame()
        game.board = {(0, 1): "r", (7, 0): "b"}
        game.turn = "b"
        game._update_winner()
        self.assertEqual(game.winner, "r")

    def test_ai_returns_a_legal_move(self):
        game = CheckersGame()
        game.turn = "b"
        selected = choose_ai_move(game)
        self.assertIsNotNone(selected)
        source, destination = selected
        legal_destinations = {
            move.destination for move in game.available_moves()[source]
        }
        self.assertIn(destination, legal_destinations)

    def test_ai_obeys_forced_capture(self):
        game = CheckersGame()
        game.board = {(2, 1): "b", (3, 2): "r", (2, 5): "b"}
        game.turn = "b"
        self.assertEqual(choose_ai_move(game), ((2, 1), (4, 3)))

    def test_ai_continues_multiple_jump(self):
        game = CheckersGame()
        game.board = {(2, 1): "b", (3, 2): "r", (5, 4): "r"}
        game.turn = "b"
        first = choose_ai_move(game)
        self.assertEqual(first, ((2, 1), (4, 3)))
        self.assertTrue(game.move(*first))
        self.assertEqual(game.forced_piece, (4, 3))
        self.assertEqual(choose_ai_move(game), ((4, 3), (6, 5)))


if __name__ == "__main__":
    unittest.main()
