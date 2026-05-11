"""
Providers layer - Cross-cutting concerns for the Strands puzzle game.

Provides random generation and other services that cut across layers.
"""

import random
from src.types import Letter, Cell, Board
from src.config import GRID_ROWS, GRID_COLS
from src.types import Row, Col


class RandomProvider:
    """
    Provides random number generation and shuffling services.
    Used for board generation and word placement.
    """
    
    @staticmethod
    def shuffle(items: list) -> list:
        """Shuffle a list and return a new shuffled list."""
        shuffled = items.copy()
        random.shuffle(shuffled)
        return shuffled
    
    @staticmethod
    def get_random_char() -> str:
        """Get a random uppercase letter A-Z."""
        return chr(random.randint(ord('A'), ord('Z')))
    
    @staticmethod
    def get_random_letter(row: int, col: int) -> Letter:
        """Create a random letter at a specific position."""
        return Letter(row, col, RandomProvider.get_random_char())
    
    @staticmethod
    def place_word_on_board(
        board: list[list[str]],
        word: str
    ) -> list[Cell] | None:
        """
        Attempt to place a word on the board at a random valid position.
        Returns the path of cells if successful, None otherwise.
        """
        # Try random starting positions and directions
        directions = [
            (0, 1),   # horizontal right
            (1, 0),   # vertical down
            (1, 1),   # diagonal down-right
            (-1, 1),  # diagonal up-right
        ]
        
        for _ in range(100):  # Try up to 100 random attempts
            start_row = random.randint(0, GRID_ROWS - 1)
            start_col = random.randint(0, GRID_COLS - 1)
            dir_row, dir_col = random.choice(directions)
            
            path = []
            valid = True
            
            for i, char in enumerate(word):
                row = start_row + i * dir_row
                col = start_col + i * dir_col
                
                if not (0 <= row < GRID_ROWS and 0 <= col < GRID_COLS):
                    valid = False
                    break
                
                path.append(Cell(row, col))
            
            if valid:
                # Check if cells are empty or match
                for cell in path:
                    if board[cell.row][cell.col] != '' and board[cell.row][cell.col] != word[path.index(cell)]:
                        valid = False
                        break
                
                if valid:
                    return path
        
        return None
