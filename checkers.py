#!/usr/bin/env python3
"""Testgame Checkers: a small two-player desktop checkers game."""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


Position = Tuple[int, int]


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


class CheckersApp:
    BOARD_SIZE = 640
    CELL = BOARD_SIZE // 8
    LIGHT = "#f1d9b5"
    DARK = "#7a4f36"
    RED = "#d84a4a"
    BLACK = "#252a34"
    GOLD = "#f6c453"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.game = CheckersGame()
        self.selected: Optional[Position] = None
        self.status = tk.StringVar()

        root.title("Testgame Checkers")
        root.resizable(False, False)
        root.configure(bg="#171b24")

        header = tk.Frame(root, bg="#171b24")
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
            text="New game",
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
            root,
            textvariable=self.status,
            font=("Sans", 12),
            fg="#c9d1d9",
            bg="#171b24",
        ).pack(fill="x", padx=16, pady=(0, 8))

        self.canvas = tk.Canvas(
            root,
            width=self.BOARD_SIZE,
            height=self.BOARD_SIZE,
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack(padx=16)
        self.canvas.bind("<Button-1>", self.on_click)

        tk.Label(
            root,
            text="Red moves first • Captures are mandatory • Multiple jumps continue automatically",
            font=("Sans", 10),
            fg="#8b949e",
            bg="#171b24",
        ).pack(pady=(8, 14))
        self.draw()

    def restart(self) -> None:
        self.game.reset()
        self.selected = None
        self.draw()

    def on_click(self, event: tk.Event) -> None:
        position = (event.y // self.CELL, event.x // self.CELL)
        legal = self.game.available_moves()

        if self.selected:
            if self.game.move(self.selected, position):
                self.selected = self.game.forced_piece
                self.draw()
                return
            self.selected = None

        if position in legal:
            self.selected = position
        self.draw()

    def draw(self) -> None:
        self.canvas.delete("all")
        legal = self.game.available_moves() if not self.game.winner else {}
        destinations = {
            move.destination
            for move in legal.get(self.selected, [])
        } if self.selected else set()

        for row in range(8):
            for col in range(8):
                x1, y1 = col * self.CELL, row * self.CELL
                x2, y2 = x1 + self.CELL, y1 + self.CELL
                color = self.DARK if (row + col) % 2 else self.LIGHT
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color)

                if (row, col) in destinations:
                    margin = self.CELL * 0.42
                    self.canvas.create_oval(
                        x1 + margin,
                        y1 + margin,
                        x2 - margin,
                        y2 - margin,
                        fill=self.GOLD,
                        outline="",
                    )

        for (row, col), piece in self.game.board.items():
            x1, y1 = col * self.CELL, row * self.CELL
            margin = 10
            outline = self.GOLD if (row, col) == self.selected else "#e5e7eb"
            width = 5 if (row, col) == self.selected else 2
            self.canvas.create_oval(
                x1 + margin,
                y1 + margin,
                x1 + self.CELL - margin,
                y1 + self.CELL - margin,
                fill=self.RED if self.game.owner(piece) == "r" else self.BLACK,
                outline=outline,
                width=width,
            )
            if piece.isupper():
                self.canvas.create_text(
                    x1 + self.CELL / 2,
                    y1 + self.CELL / 2,
                    text="♛",
                    font=("Sans", 28, "bold"),
                    fill=self.GOLD,
                )

        if self.game.winner:
            name = "Red" if self.game.winner == "r" else "Black"
            self.status.set(f"{name} wins! Select New game to play again.")
        elif self.game.forced_piece:
            self.status.set("Continue the capture with the highlighted piece.")
        else:
            name = "Red" if self.game.turn == "r" else "Black"
            capture = any(move.captured for moves in legal.values() for move in moves)
            suffix = " — capture required" if capture else ""
            self.status.set(f"{name}'s turn{suffix}")


def main() -> None:
    root = tk.Tk()
    CheckersApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
