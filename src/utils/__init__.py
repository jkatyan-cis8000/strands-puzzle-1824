"""
Utils layer - Pure helper utilities for the Strands puzzle game.

No internal imports, no domain logic.
"""

from src.types import Cell, Row, Col, Board


def find_adjacent_cells(row: int, col: int) -> list[Cell]:
    """
    Find all adjacent cells (8 directions) to a given cell.
    Returns cells that are within the 6x8 board bounds.
    """
    adjacent = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 6 and 0 <= new_col < 8:
                adjacent.append(Cell(new_row, new_col))
    return adjacent


def cells_are_adjacent(cell1: Cell, cell2: Cell) -> bool:
    """Check if two cells are adjacent (including diagonally)."""
    return abs(cell1.row - cell2.row) <= 1 and abs(cell1.col - cell2.col) <= 1


def path_is_valid(path: list[Cell]) -> bool:
    """
    Check if a path forms a valid word path.
    Each consecutive pair of cells must be adjacent.
    """
    if len(path) < 1:
        return False
    for i in range(len(path) - 1):
        if not cells_are_adjacent(path[i], path[i + 1]):
            return False
    return True


def get_path_letters(board: Board, path: list[Cell]) -> str:
    """Get the string formed by following a path on the board."""
    letters = []
    for cell in path:
        letter = board.get_letter(cell.row, cell.col)
        if letter is not None:
            letters.append(letter.char)
    return "".join(letters)


def is_path_edge_touching(path: list[Cell]) -> bool:
    """
    Check if a path touches two opposite sides of the board.
    Used to identify spangrams.
    """
    if not path:
        return False
    
    rows = {c.row for c in path}
    cols = {c.col for c in path}
    
    # Touches top (row 0) and bottom (row 5)
    touches_top_bottom = 0 in rows and 5 in rows
    # Touches left (col 0) and right (col 7)
    touches_left_right = 0 in cols and 7 in cols
    
    return touches_top_bottom or touches_left_right
