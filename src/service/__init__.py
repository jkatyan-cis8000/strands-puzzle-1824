"""
Service layer - Business logic for the Strands puzzle game.

Contains game rules, validation, and core game mechanics.
"""

from src.types import (
    Board, Word, Letter, Cell, GameState
)
from src.config import GRID_ROWS, GRID_COLS, HINT_THRESHOLD
from src.utils import (
    find_adjacent_cells, path_is_valid, 
    get_path_letters, is_path_edge_touching
)
from src.repo import WordRepository


class GameService:
    """
    Core game logic service.
    Handles word finding, validation, and game state management.
    """
    
    @classmethod
    def create_board(cls, theme: str) -> Board:
        """
        Create a new game board for a given theme.
        Places theme words and fills remaining cells with random letters.
        """
        from src.providers import RandomProvider
        
        # Get theme words
        theme_words = WordRepository.get_theme_words(theme)
        spangram = WordRepository.get_spangram(theme, theme_words)
        
        # Initialize empty board
        board_grid: list[list[str]] = [['' for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        placed_words: list[tuple[str, list[Cell]]] = []
        
        # Try to place all words (simplified - just fill with random letters for now)
        # In a real implementation, this would place words Strategically
        
        # Fill with random letters
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                board_grid[row][col] = RandomProvider.get_random_char()
        
        # Convert to Board type
        letters = tuple(
            tuple(
                Letter(row, col, board_grid[row][col])
                for col in range(GRID_COLS)
            )
            for row in range(GRID_ROWS)
        )
        
        return Board(letters)
    
    @classmethod
    def find_words(
        cls,
        board: Board,
        theme_words: list[str]
    ) -> list[Word]:
        """
        Find all words on the board, categorizing them as theme or non-theme.
        Uses DFS to explore all possible paths.
        """
        found_words: list[Word] = []
        visited_paths: set[tuple[Cell, ...]] = set()
        
        def dfs(
            row: int,
            col: int,
            path: list[Cell],
            current_word: str,
            visited: set[Cell]
        ) -> None:
            """Depth-first search to find words starting from a cell."""
            if len(current_word) > 12:  # Max word length
                return
            
            cell = Cell(row, col)
            if cell in visited:
                return
            
            visited.add(cell)
            path.append(cell)
            current_word += board.get_letter(row, col).char
            
            # Check if current word is valid
            if len(current_word) >= 4:
                path_tuple = tuple(path)
                if path_tuple not in visited_paths:
                    visited_paths.add(path_tuple)
                    word_upper = current_word.upper()
                    
                    is_theme = word_upper in [w.upper() for w in theme_words]
                    
                    cells = tuple(board.get_letter(c.row, c.col) for c in path)
                    is_spangram = is_path_edge_touching(path) and is_theme
                    
                    word = Word(
                        text=current_word,
                        cells=cells,
                        is_theme=is_theme,
                        is_spangram=is_spangram
                    )
                    found_words.append(word)
            
            # Continue DFS to adjacent cells
            for adj in find_adjacent_cells(row, col):
                dfs(adj.row, adj.col, path.copy(), current_word, visited.copy())
        
        # Start DFS from every cell
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                dfs(row, col, [], "", set())
        
        return found_words
    
    @classmethod
    def validate_word(
        cls,
        board: Board,
        path: list[Cell]
    ) -> Word | None:
        """
        Validate a word formed by a path on the board.
        Returns the Word if valid, None otherwise.
        """
        if not path_is_valid(path):
            return None
        
        if len(path) < 4:
            return None
        
        # Get letters from path
        letters = []
        for cell in path:
            letter = board.get_letter(cell.row, cell.col)
            if letter is None:
                return None
            letters.append(letter)
        
        word_text = "".join(l.char for l in letters)
        
        return Word(
            text=word_text,
            cells=tuple(letters),
            is_theme=False,
            is_spangram=is_path_edge_touching(path)
        )
    
    @classmethod
    def check_hint_unlock(
        cls,
        found_words: list[Word]
    ) -> bool:
        """
        Check if a hint should be unlocked.
        Returns True if 3 non-theme words have been found.
        """
        non_theme_count = sum(1 for w in found_words if not w.is_theme)
        return non_theme_count > 0 and non_theme_count % HINT_THRESHOLD == 0
    
    @classmethod
    def is_game_complete(
        cls,
        found_words: list[Word],
        theme_words: list[str]
    ) -> bool:
        """
        Check if the game is complete.
        Game is complete when all theme words are found.
        """
        found_theme_words = {w.text.upper() for w in found_words if w.is_theme}
        theme_words_upper = {w.upper() for w in theme_words}
        return found_theme_words == theme_words_upper
    
    @classmethod
    def calculate_score(
        cls,
        found_words: list[Word]
    ) -> int:
        """
        Calculate score based on found words.
        Longer words and spangrams score more points.
        """
        score = 0
        for word in found_words:
            word_len = len(word.text)
            if word.is_spangram:
                score += word_len * 5  # Spangram bonus
            elif word.is_theme:
                score += word_len * 3  # Theme word bonus
            else:
                score += word_len  # Normal word
        return score
