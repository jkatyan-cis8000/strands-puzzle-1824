"""
UI layer - User interface for the Strands puzzle game.

Handles user input, display, and interaction with the game state.
"""

from src.types import GameState, Board, Word, Letter, Cell
from src.service import GameService
from src.providers import RandomProvider


class CLIClient:
    """
    Command-line interface for the Strands puzzle game.
    Handles user interaction, display formatting, and input parsing.
    """
    
    def __init__(self):
        self.current_state: GameState | None = None
        self.hints_used: int = 0
    
    def display_board(self, board: Board) -> None:
        """Display the current board state."""
        # Build grid display
        grid_lines = []
        for row in range(len(board.letters)):
            row_chars = []
            for col in range(len(board.letters[row])):
                letter = board.letters[row][col]
                row_chars.append(f" {letter.char} ")
            grid_lines.append(" ".join(row_chars))
        
        print("\n" + "=" * 25)
        print("  STRANDS PUZZLE")
        print("=" * 25)
        for line in grid_lines:
            print(f"  {line}")
        print("=" * 25 + "\n")
    
    def display_state(self, state: GameState) -> None:
        """Display current game state including found words."""
        self.display_board(state.board)
        
        # Show found words
        found_words = [w for w in state.found_words if w.is_theme]
        spangrams = [w for w in state.found_words if w.is_spangram]
        other_words = [w for w in state.found_words if not w.is_theme and not w.is_spangram]
        
        if spangrams:
            print("SPANGRAMS FOUND:")
            for w in spangrams:
                print(f"  ✓ {w.text}")
        
        if found_words:
            print("\nTHEME WORDS FOUND:")
            for w in found_words:
                print(f"  ✓ {w.text}")
        
        if other_words:
            print(f"\nOTHER WORDS FOUND: {len(other_words)}")
        
        print(f"\nScore: {GameService.calculate_score(list(state.found_words))}")
    
    def display_theme(self, theme: str) -> None:
        """Display the current theme."""
        print(f"\nTheme: {theme}")
        print("Find words related to this theme!")
        print("One word will be a spangram (touches two opposite sides).\n")
    
    def display_found_words(self, found_words: tuple[Word, ...]) -> None:
        """Display all found words by category."""
        theme_words = [w for w in found_words if w.is_theme]
        spangrams = [w for w in found_words if w.is_spangram]
        other_words = [w for w in found_words if not w.is_theme and not w.is_spangram]
        
        print("\nFound Words:")
        if spangrams:
            print("  Spangrams:", ", ".join(w.text for w in spangrams))
        if theme_words:
            print("  Theme words:", ", ".join(w.text for w in theme_words))
        if other_words:
            print("  Other words:", ", ".join(w.text for w in other_words))
    
    def display_hints(self, found_words: tuple[Word, ...]) -> None:
        """Display hint status."""
        from src.config import HINT_THRESHOLD
        
        non_theme = sum(1 for w in found_words if not w.is_theme)
        hints_available = non_theme // HINT_THRESHOLD
        
        print(f"\nNon-theme words found: {non_theme}")
        print(f"Hints available: {hints_available - self.hints_used}")
    
    def parse_input(self, input_str: str) -> list[Cell] | None:
        """
        Parse user input into a list of cells.
        Input format: "row,col row,col row,col" or similar.
        """
        try:
            parts = input_str.strip().split()
            cells = []
            for part in parts:
                if ',' in part:
                    row_str, col_str = part.split(',')
                    row, col = int(row_str), int(col_str)
                    if 0 <= row < 6 and 0 <= col < 8:
                        cells.append(Cell(row, col))
                    else:
                        return None
            if len(cells) >= 4:
                return cells
            return None
        except (ValueError, IndexError):
            return None
    
    def play(self, theme: str = "SUMMER") -> None:
        """
        Main game loop. Runs until all theme words are found.
        """
        from src.runtime import GameEngine
        
        # Initialize game
        state = GameEngine.create_game_state(theme)
        self.current_state = state
        
        # Get theme words for reference
        from src.repo import WordRepository
        theme_words = WordRepository.get_theme_words(theme)
        
        print("\n" + "=" * 30)
        print("  Welcome to STRANDS!")
        print("=" * 30)
        
        while True:
            self.display_state(state)
            self.display_theme(theme)
            self.display_hints(state.found_words)
            
            print("\nEnter word cells (e.g., '0,0 0,1 0,2 0,3') or 'quit' to exit:")
            print("Enter 'hint' for a theme word:")
            
            user_input = input("> ").strip().lower()
            
            if user_input == 'quit':
                print("\nThanks for playing!")
                break
            
            if user_input == 'hint':
                if self.hints_used >= 3:
                    print("No more hints available yet!")
                else:
                    remaining = GameEngine.get_remaining_words(state.found_words, theme)
                    if remaining:
                        print(f"\nHint: One remaining word is '{remaining[0]}'")
                        self.hints_used += 1
                    else:
                        print("All words found!")
                continue
            
            # Parse and process input
            path = self.parse_input(user_input)
            if path is None:
                print("Invalid input. Try again.")
                continue
            
            # Process turn
            state, word, message = GameEngine.play_turn(state, path)
            print(f"\n{message}")
            
            # Check win condition
            if GameEngine.is_game_complete(state, theme):
                self.display_state(state)
                print(f"\n🎉 Congratulations! You found all theme words!")
                print(f"Final Score: {GameService.calculate_score(list(state.found_words))}")
                break
