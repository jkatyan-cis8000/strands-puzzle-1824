"""
Runtime layer - Application lifecycle and orchestration for the Strands puzzle game.

Manages the main game loop and state transitions.
"""

from src.types import Board, GameState, Word, Theme, Cell
from src.config import GRID_ROWS, GRID_COLS
from src.repo import WordRepository
from src.service import GameService
from src.providers import RandomProvider


class GameEngine:
    """
    Main game engine that orchestrates the game flow.
    Creates game states, manages transitions, and coordinates services.
    """
    
    @classmethod
    def create_game_state(cls, theme: str) -> GameState:
        """
        Create a new game state with a random board.
        """
        board = GameService.create_board(theme)
        found_words: list[Word] = []
        return GameState(board=board, found_words=tuple(found_words), theme=theme)
    
    @classmethod
    def play_turn(
        cls,
        state: GameState,
        path: list[Cell]
    ) -> tuple[GameState, Word | None, str]:
        """
        Process a player's turn by validating their word selection.
        Returns the new state, found word (if any), and a message.
        """
        word = GameService.validate_word(state.board, path)
        
        if word is None:
            return state, None, "Invalid word path"
        
        # Check if this word was already found
        found_texts = {w.text.upper() for w in state.found_words}
        if word.text.upper() in found_texts:
            return state, None, "Word already found"
        
        # Update state
        new_words = list(state.found_words) + [word]
        new_state = GameState(
            board=state.board,
            found_words=tuple(new_words),
            theme=state.theme
        )
        
        # Determine message based on word type
        if word.is_spangram:
            message = f"SPANGRAM! {word.text}"
        elif word.is_theme:
            message = f"Theme word found: {word.text}"
        else:
            message = f"Found: {word.text}"
        
        return new_state, word, message
    
    @classmethod
    def get_remaining_words(
        cls,
        found_words: tuple[Word, ...],
        theme: str
    ) -> list[str]:
        """Get list of remaining theme words to find."""
        theme_words = WordRepository.get_theme_words(theme)
        found_texts = {w.text.upper() for w in found_words if w.is_theme}
        remaining = []
        for word in theme_words:
            if word.upper() not in found_texts:
                remaining.append(word)
        return remaining
    
    @classmethod
    def get_spangram(cls, theme: str) -> str:
        """Get the spangram for a theme."""
        theme_words = WordRepository.get_theme_words(theme)
        return WordRepository.get_spangram(theme, theme_words)
    
    @classmethod
    def generate_board(cls, theme: str) -> Board:
        """Generate a new board for a theme."""
        return GameService.create_board(theme)
    
    @classmethod
    def is_game_complete(cls, state: GameState, theme: str) -> bool:
        """Check if all theme words have been found."""
        theme_words = WordRepository.get_theme_words(theme)
        return GameService.is_game_complete(list(state.found_words), list(theme_words))
    
    @classmethod
    def calculate_hint_cost(cls, hints_used: int) -> int:
        """Calculate how many non-theme words needed for next hint."""
        from src.config import HINT_THRESHOLD
        return HINT_THRESHOLD - (hints_used * HINT_THRESHOLD)
