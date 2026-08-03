#!/usr/bin/env python3
"""Testgame Checkers: a small two-player desktop checkers game."""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


Position = Tuple[int, int]
AI_DEPTHS = {"easy": 1, "medium": 3, "hard": 5}


@dataclass(frozen=True)
class Move:
    destination: Position
    captured: Optional[Position] = None


class CheckersGame:
    """Pure game model implementing English/American checkers movement."""

    def __init__(self) -> None:
        self.board: Dict[Position, str] = {}
        self.turn = "r"
        self.forced_piece: Optional[Position] = None
        self.winner: Optional[str] = None
        self.reset()

    def reset(self) -> None:
        self.board = {}
        for row in range(3):
            for col in range(8):
                if (row + col) % 2 == 1:
                    self.board[(row, col)] = "b"
        for row in range(5, 8):
            for col in range(8):
                if (row + col) % 2 == 1:
                    self.board[(row, col)] = "r"
        self.turn = "r"
        self.forced_piece = None
        self.winner = None

    @staticmethod
    def owner(piece: str) -> str:
        return piece.lower()

    @staticmethod
    def opponent(player: str) -> str:
        return "b" if player == "r" else "r"

    @staticmethod
    def directions(piece: str) -> List[Position]:
        if piece.isupper():
            return [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        step = -1 if piece == "r" else 1
        return [(step, -1), (step, 1)]

    @staticmethod
    def inside(position: Position) -> bool:
        row, col = position
        return 0 <= row < 8 and 0 <= col < 8

    def captures_from(self, source: Position) -> List[Move]:
        piece = self.board.get(source)
        if not piece:
            return []
        row, col = source
        moves: List[Move] = []
        for dr, dc in self.directions(piece):
            middle = (row + dr, col + dc)
            landing = (row + 2 * dr, col + 2 * dc)
            middle_piece = self.board.get(middle)
            if (
                self.inside(landing)
                and landing not in self.board
                and middle_piece
                and self.owner(middle_piece) != self.owner(piece)
            ):
                moves.append(Move(landing, middle))
        return moves

    def steps_from(self, source: Position) -> List[Move]:
        piece = self.board.get(source)
        if not piece:
            return []
        row, col = source
        moves: List[Move] = []
        for dr, dc in self.directions(piece):
            landing = (row + dr, col + dc)
            if self.inside(landing) and landing not in self.board:
                moves.append(Move(landing))
        return moves

    def available_moves(self, player: Optional[str] = None) -> Dict[Position, List[Move]]:
        player = player or self.turn
        sources = [
            position
            for position, piece in self.board.items()
            if self.owner(piece) == player
        ]
        if player == self.turn and self.forced_piece:
            sources = [self.forced_piece]

        captures = {
            source: found
            for source in sources
            if (found := self.captures_from(source))
        }
        if captures:
            return captures
        if player == self.turn and self.forced_piece:
            return {}
        return {
            source: found
            for source in sources
            if (found := self.steps_from(source))
        }

    def move(self, source: Position, destination: Position) -> bool:
        if self.winner:
            return False
        legal = self.available_moves()
        selected = next(
            (move for move in legal.get(source, []) if move.destination == destination),
            None,
        )
        if not selected:
            return False

        piece = self.board.pop(source)
        if selected.captured:
            self.board.pop(selected.captured)

        promoted = (piece == "r" and destination[0] == 0) or (
            piece == "b" and destination[0] == 7
        )
        if promoted:
            piece = piece.upper()
        self.board[destination] = piece

        if selected.captured and not promoted and self.captures_from(destination):
            self.forced_piece = destination
        else:
            self.forced_piece = None
            self.turn = self.opponent(self.turn)

        self._update_winner()
        return True

    def _update_winner(self) -> None:
        players = {self.owner(piece) for piece in self.board.values()}
        if "r" not in players:
            self.winner = "b"
        elif "b" not in players:
            self.winner = "r"
        elif not self.available_moves(self.turn):
            self.winner = self.opponent(self.turn)


def _move_options(game: CheckersGame) -> List[Tuple[Position, Position]]:
    return [
        (source, move.destination)
        for source, moves in sorted(game.available_moves().items())
        for move in sorted(moves, key=lambda item: item.destination)
    ]


def _copy_game(game: CheckersGame) -> CheckersGame:
    copied = CheckersGame.__new__(CheckersGame)
    copied.board = dict(game.board)
    copied.turn = game.turn
    copied.forced_piece = game.forced_piece
    copied.winner = game.winner
    return copied


def _evaluate(game: CheckersGame, ai_player: str) -> int:
    if game.winner == ai_player:
        return 10000
    if game.winner == game.opponent(ai_player):
        return -10000

    score = 0
    for (row, col), piece in game.board.items():
        value = 175 if piece.isupper() else 100
        if 2 <= row <= 5 and 2 <= col <= 5:
            value += 8
        if not piece.isupper():
            value += row * 2 if piece == "b" else (7 - row) * 2
        score += value if game.owner(piece) == ai_player else -value
    return score


def _minimax(
    game: CheckersGame,
    depth: int,
    ai_player: str,
    alpha: int,
    beta: int,
) -> int:
    if depth == 0 or game.winner:
        return _evaluate(game, ai_player)

    options = _move_options(game)
    if not options:
        game._update_winner()
        return _evaluate(game, ai_player)

    maximizing = game.turn == ai_player
    if maximizing:
        best = -100000
        for source, destination in options:
            child = _copy_game(game)
            child.move(source, destination)
            best = max(best, _minimax(child, depth - 1, ai_player, alpha, beta))
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best

    best = 100000
    for source, destination in options:
        child = _copy_game(game)
        child.move(source, destination)
        best = min(best, _minimax(child, depth - 1, ai_player, alpha, beta))
        beta = min(beta, best)
        if beta <= alpha:
            break
    return best


def choose_ai_move(
    game: CheckersGame,
    ai_player: str = "b",
    depth: int = 3,
) -> Optional[Tuple[Position, Position]]:
    """Choose a deterministic move with a small alpha-beta minimax search."""
    if game.winner or game.turn != ai_player:
        return None

    options = _move_options(game)
    best_move: Optional[Tuple[Position, Position]] = None
    best_score = -100000
    for source, destination in options:
        child = _copy_game(game)
        child.move(source, destination)
        score = _minimax(child, depth - 1, ai_player, -100000, 100000)
        if score > best_score:
            best_score = score
            best_move = (source, destination)
    return best_move


def calculate_board_geometry(width: int, height: int) -> Tuple[float, float, float, float]:
    """Return centered board size, offsets, and cell size for a canvas."""
    size = float(max(8, min(width, height)))
    return size, (width - size) / 2, (height - size) / 2, size / 8


class CheckersApp:
    INITIAL_BOARD_SIZE = 640
    LIGHT = "#f1d9b5"
    DARK = "#7a4f36"
    RED = "#d84a4a"
    BLACK = "#252a34"
    GOLD = "#f6c453"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.game = CheckersGame()
        self.selected: Optional[Position] = None
        self.mode: Optional[int] = None
        self.ai_level: Optional[str] = None
        self.ai_job: Optional[str] = None
        self.status = tk.StringVar()
        self.canvas_width = self.INITIAL_BOARD_SIZE
        self.canvas_height = self.INITIAL_BOARD_SIZE
        self.board_size = float(self.INITIAL_BOARD_SIZE)
        self.offset_x = 0.0
        self.offset_y = 0.0
        self.cell = self.board_size / 8

        root.title("Testgame Checkers")
        root.geometry("720x820")
        root.minsize(480, 620)
        root.resizable(True, True)
        root.configure(bg="#171b24")
        self.show_menu()

    def clear_root(self) -> None:
        if self.ai_job:
            self.root.after_cancel(self.ai_job)
            self.ai_job = None
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_menu(self) -> None:
        self.clear_root()
        self.mode = None
        self.ai_level = None
        self.selected = None

        menu = tk.Frame(self.root, bg="#171b24", padx=58, pady=42)
        menu.pack(expand=True)
        tk.Label(
            menu,
            text="TESTGAME",
            font=("Sans", 14, "bold"),
            fg="#3a86ff",
            bg="#171b24",
        ).pack()
        tk.Label(
            menu,
            text="CHECKERS",
            font=("Sans", 34, "bold"),
            fg="#f5f7fa",
            bg="#171b24",
        ).pack(pady=(0, 6))
        tk.Label(
            menu,
            text="Choose how you want to play",
            font=("Sans", 12),
            fg="#9da7b3",
            bg="#171b24",
        ).pack(pady=(0, 28))

        preview = tk.Canvas(
            menu,
            width=240,
            height=120,
            bg="#171b24",
            highlightthickness=0,
        )
        preview.pack(pady=(0, 26))
        preview.create_oval(22, 18, 118, 114, fill=self.RED, outline="#e5e7eb", width=3)
        preview.create_oval(122, 18, 218, 114, fill=self.BLACK, outline="#e5e7eb", width=3)
        preview.create_text(120, 66, text="VS", fill=self.GOLD, font=("Sans", 14, "bold"))

        self.menu_button(
            menu,
            "1 PLAYER  •  VS COMPUTER",
            self.show_difficulty_menu,
            "#3a86ff",
        ).pack(fill="x", pady=6)
        self.menu_button(
            menu,
            "2 PLAYERS  •  LOCAL GAME",
            lambda: self.start_game(2),
            "#424b5a",
        ).pack(fill="x", pady=6)
        tk.Label(
            menu,
            text="Red always moves first",
            font=("Sans", 10),
            fg="#6f7a87",
            bg="#171b24",
        ).pack(pady=(20, 0))

    def show_difficulty_menu(self) -> None:
        self.clear_root()
        menu = tk.Frame(self.root, bg="#171b24", padx=58, pady=42)
        menu.pack(expand=True)
        tk.Label(
            menu,
            text="COMPUTER OPPONENT",
            font=("Sans", 13, "bold"),
            fg="#3a86ff",
            bg="#171b24",
        ).pack()
        tk.Label(
            menu,
            text="CHOOSE DIFFICULTY",
            font=("Sans", 27, "bold"),
            fg="#f5f7fa",
            bg="#171b24",
        ).pack(pady=(4, 8))
        tk.Label(
            menu,
            text="You play Red. The computer plays Black.",
            font=("Sans", 11),
            fg="#9da7b3",
            bg="#171b24",
        ).pack(pady=(0, 24))

        levels = [
            ("EASY", "Quick, one-move decisions", "easy", "#2a9d8f"),
            ("MEDIUM", "Looks several moves ahead", "medium", "#3a86ff"),
            ("HARD", "Deeper and more defensive search", "hard", "#d84a4a"),
        ]
        for title, description, level, color in levels:
            self.menu_button(
                menu,
                f"{title}  •  {description}",
                lambda selected=level: self.start_game(1, selected),
                color,
            ).pack(fill="x", pady=6)

        self.menu_button(menu, "← BACK", self.show_menu, "#424b5a").pack(
            fill="x", pady=(20, 0)
        )

    @staticmethod
    def menu_button(parent: tk.Widget, text: str, command, color: str) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Sans", 11, "bold"),
            bg=color,
            fg="white",
            activebackground="#5a9aff",
            activeforeground="white",
            relief="flat",
            padx=20,
            pady=13,
            cursor="hand2",
        )

    def start_game(self, mode: int, ai_level: Optional[str] = None) -> None:
        self.clear_root()
        self.mode = mode
        self.ai_level = ai_level
        self.game.reset()
        self.selected = None

        header = tk.Frame(self.root, bg="#171b24")
        header.pack(fill="x", padx=16, pady=(14, 8))
        tk.Label(
            header,
            text="TESTGAME CHECKERS",
            font=("Sans", 18, "bold"),
            fg="#f5f7fa",
            bg="#171b24",
        ).pack(side="left")
        tk.Button(
            header,
            text="Menu",
            command=self.show_menu,
            bg="#424b5a",
            fg="white",
            activebackground="#596474",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        ).pack(side="right", padx=(8, 0))
        tk.Button(
            header,
            text="Restart",
            command=self.restart,
            bg="#3a86ff",
            fg="white",
            activebackground="#5a9aff",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
        ).pack(side="right")

        tk.Label(
            self.root,
            textvariable=self.status,
            font=("Sans", 12),
            fg="#c9d1d9",
            bg="#171b24",
        ).pack(fill="x", padx=16, pady=(0, 8))

        self.canvas = tk.Canvas(
            self.root,
            width=self.INITIAL_BOARD_SIZE,
            height=self.INITIAL_BOARD_SIZE,
            bg="#171b24",
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack(fill="both", expand=True, padx=16)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Configure>", self.on_canvas_resize)

        tk.Label(
            self.root,
            text=(
                f"You are Red • Computer: {(ai_level or 'medium').title()} • Captures are mandatory"
                if mode == 1
                else "Red moves first • Captures are mandatory • Multiple jumps continue automatically"
            ),
            font=("Sans", 10),
            fg="#8b949e",
            bg="#171b24",
        ).pack(pady=(8, 14))
        self.draw()

    def on_canvas_resize(self, event: tk.Event) -> None:
        self.canvas_width = max(8, event.width)
        self.canvas_height = max(8, event.height)
        (
            self.board_size,
            self.offset_x,
            self.offset_y,
            self.cell,
        ) = calculate_board_geometry(self.canvas_width, self.canvas_height)
        self.draw()

    def restart(self) -> None:
        if self.ai_job:
            self.root.after_cancel(self.ai_job)
            self.ai_job = None
        self.game.reset()
        self.selected = None
        self.draw()

    def on_click(self, event: tk.Event) -> None:
        if self.game.winner or (self.mode == 1 and self.game.turn == "b"):
            return
        board_x = event.x - self.offset_x
        board_y = event.y - self.offset_y
        if not (0 <= board_x < self.board_size and 0 <= board_y < self.board_size):
            return
        position = (int(board_y // self.cell), int(board_x // self.cell))
        legal = self.game.available_moves()

        if self.selected:
            if self.game.move(self.selected, position):
                self.selected = self.game.forced_piece
                self.draw()
                if self.mode == 1 and self.game.turn == "b" and not self.game.winner:
                    self.schedule_ai()
                return
            self.selected = None

        if position in legal:
            self.selected = position
        self.draw()

    def schedule_ai(self) -> None:
        if not self.ai_job:
            self.ai_job = self.root.after(350, self.perform_ai_move)

    def perform_ai_move(self) -> None:
        self.ai_job = None
        if self.mode != 1 or self.game.winner or self.game.turn != "b":
            return
        depth = AI_DEPTHS.get(self.ai_level or "medium", 3)
        selected = choose_ai_move(self.game, ai_player="b", depth=depth)
        if selected:
            self.game.move(*selected)
        else:
            self.game._update_winner()
        self.selected = self.game.forced_piece
        self.draw()
        if self.game.turn == "b" and not self.game.winner:
            self.schedule_ai()

    def draw(self) -> None:
        self.canvas.delete("all")
        legal = self.game.available_moves() if not self.game.winner else {}
        destinations = {
            move.destination
            for move in legal.get(self.selected, [])
        } if self.selected else set()

        for row in range(8):
            for col in range(8):
                x1 = self.offset_x + col * self.cell
                y1 = self.offset_y + row * self.cell
                x2, y2 = x1 + self.cell, y1 + self.cell
                color = self.DARK if (row + col) % 2 else self.LIGHT
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color)

                if (row, col) in destinations:
                    margin = self.cell * 0.42
                    self.canvas.create_oval(
                        x1 + margin,
                        y1 + margin,
                        x2 - margin,
                        y2 - margin,
                        fill=self.GOLD,
                        outline="",
                    )

        for (row, col), piece in self.game.board.items():
            x1 = self.offset_x + col * self.cell
            y1 = self.offset_y + row * self.cell
            margin = max(4, self.cell * 0.12)
            outline = self.GOLD if (row, col) == self.selected else "#e5e7eb"
            width = 5 if (row, col) == self.selected else 2
            self.canvas.create_oval(
                x1 + margin,
                y1 + margin,
                x1 + self.cell - margin,
                y1 + self.cell - margin,
                fill=self.RED if self.game.owner(piece) == "r" else self.BLACK,
                outline=outline,
                width=width,
            )
            if piece.isupper():
                self.canvas.create_text(
                    x1 + self.cell / 2,
                    y1 + self.cell / 2,
                    text="♛",
                    font=("Sans", max(14, int(self.cell * 0.35)), "bold"),
                    fill=self.GOLD,
                )

        if self.game.winner:
            name = "Red" if self.game.winner == "r" else "Black"
            if self.mode == 1:
                self.status.set("You win!" if self.game.winner == "r" else "Computer wins!")
            else:
                self.status.set(f"{name} wins!")
        elif self.mode == 1 and self.game.turn == "b":
            level = (self.ai_level or "medium").title()
            self.status.set(f"Computer is thinking… ({level})")
        elif self.game.forced_piece:
            self.status.set("Continue the capture with the highlighted piece.")
        else:
            name = "Red" if self.game.turn == "r" else "Black"
            capture = any(move.captured for moves in legal.values() for move in moves)
            suffix = " — capture required" if capture else ""
            if self.mode == 1:
                self.status.set(f"Your turn{suffix}")
            else:
                self.status.set(f"{name}'s turn{suffix}")


def main() -> None:
    root = tk.Tk()
    CheckersApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
