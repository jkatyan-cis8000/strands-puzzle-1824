"""
Config layer - Constants and settings for the Strands puzzle game.
"""

from src.types import Row, Col

# Grid dimensions
GRID_ROWS: int = 6
GRID_COLS: int = 8

# Hint system
HINT_THRESHOLD: int = 3  # Unlock hint every 3 non-theme words

# Game constraints
MIN_THEME_WORDS: int = 2
MAX_THEME_WORDS: int = 4
MIN_WORDS_FOR_THEME: int = 7  # Minimum theme words to make a valid puzzle

# Path constraints
MIN_WORD_LENGTH: int = 4  # Minimum length for valid words

# Theme database (simplified for now)
DEFAULT_THEMES: tuple[str, ...] = (
    "SUMMER",
    "CINEMA",
    "ANIMALS",
    "COUNTRIES",
    "FRUITS",
    "COLORS",
    "SPORTS",
    "CITIES",
    "OCEAN",
    "SPACE",
)
