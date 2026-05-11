"""
Types layer - Pure type definitions for the Strands puzzle game.

All types are immutable dataclasses for clean state management.
"""

from dataclasses import dataclass
from typing import NewType

# Basic type definitions
Row = NewType("Row", int)
Col = NewType("Col", int)
Char = NewType("Char", str)


@dataclass(frozen=True)
class Letter:
    """Represents a single letter cell on the board."""
    row: int
    col: int
    char: str


@dataclass(frozen=True)
class Cell:
    """Represents a cell position (row, col)."""
    row: int
    col: int


@dataclass(frozen=True)
class Word:
    """
    Represents a found word.
    - text: the word string
    - cells: list of Letter objects that form this word
    - is_theme: whether this is a theme word
    - is_spangram: whether this is the spangram (touches two sides)
    """
    text: str
    cells: tuple[Letter, ...]
    is_theme: bool
    is_spangram: bool

    def __post_init__(self) -> None:
        if len(self.cells) == 0:
            raise ValueError("Word must have at least one cell")


@dataclass(frozen=True)
class Board:
    """
    Represents the 6x8 game board.
    - letters: 2D tuple of Letter objects, indexed [row][col]
    """
    letters: tuple[tuple[Letter, ...], ...]

    def __post_init__(self) -> None:
        if len(self.letters) != 6:
            raise ValueError("Board must have 6 rows")
        for row in self.letters:
            if len(row) != 8:
                raise ValueError("Board must have 8 columns")

    def get_letter(self, row: int, col: int) -> Letter | None:
        """Get the letter at a position, or None if out of bounds."""
        if 0 <= row < 6 and 0 <= col < 8:
            return self.letters[row][col]
        return None


@dataclass(frozen=True)
class GameState:
    """
    Represents the current state of the game.
    - board: the current board state
    - found_words: list of words found so far
    - theme: the current puzzle theme
    """
    board: Board
    found_words: tuple[Word, ...]
    theme: str


@dataclass(frozen=True)
class Theme:
    """Represents a puzzle theme with its words."""
    name: str
    words: tuple[str, ...]
    spangram: str
