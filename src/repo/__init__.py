"""
Repo layer - Data access for the Strands puzzle game.

Provides access to word data, themes, and word lists.
"""

from src.types import Theme
from src.config import DEFAULT_THEMES, MIN_WORDS_FOR_THEME


class WordRepository:
    """
    Repository for theme word data.
    In a real implementation, this would fetch from a database or API.
    For now, provides hardcoded theme data.
    """
    
    # Theme data - in production, this would be in an external file or database
    _THEME_WORDS: dict[str, tuple[str, ...]] = {
        "SUMMER": (
            "BEACH", "SUNNY", "WATER", "BEACH", "HEAT", "SUMMER", 
            "SAND", "OCEAN", "SUNSET", "SWIM", "CAMP", "FIRE"
        ),
        "CINEMA": (
            "MOVIE", "TICKET", "POPcorn", "SCENE", "ACTOR", "DRAMA",
            "CINEMA", "LIGHT", "STAGE", "SCRIPT", "DIRECTOR", "CAMERA"
        ),
        "ANIMALS": (
            "LION", "TIGER", "BEAR", "WOLF", "ZEBRA", "PANDA",
            "EAGLE", "SHARK", "WHALE", "FROG", "SNAKE", "LIZARD"
        ),
        "COUNTRIES": (
            "FRANCE", "GERMANY", "SPAIN", "ITALY", "GREECE", "JAPAN",
            "CHINA", "INDIA", "BRAZIL", "MEXICO", "CANADA", "EGYPT"
        ),
        "FRUITS": (
            "APPLE", "BANANA", "CHERRY", "DATE", "GRAPE", "LEMON",
            "MANGO", "ORANGE", "PEACH", "PLUM", "TANGERINE", "WATERMELON"
        ),
        "COLORS": (
            "RED", "BLUE", "GREEN", "YELLOW", "ORANGE", "PURPLE",
            "BLACK", "WHITE", "PINK", "BROWN", "GREY", "CYAN"
        ),
        "SPORTS": (
            "SOCCER", "BASKET", "TENNIS", "GOLF", "SWIM", "RUN",
            "SKI", "SURF", "BOX", "RUGBY", "CRICKET", "HOCKEY"
        ),
        "CITIES": (
            "PARIS", "LONDON", "TOKYO", "BERLIN", "MADRID", "ROME",
            "AMSTERDAM", "VIENNA", "SYDNEY", "DUBAI", "NEWYORK", "CHICAGO"
        ),
        "OCEAN": (
            "WHALE", "SHARK", "CORAL", "REEF", "TIDE", "WAVE",
            "SALT", "DEEP", "BLUE", "SEAL", "OCTOPUS", "CRAB"
        ),
        "SPACE": (
            "MOON", "STAR", "PLANET", "GALAXY", "COMET", "ASTEROID",
            "ORBIT", "ROCKET", "ALIEN", "COSMOS", "NEBULA", "PULSAR"
        ),
    }
    
    @classmethod
    def get_theme_words(cls, theme: str) -> tuple[str, ...]:
        """Get the list of words for a theme."""
        theme_upper = theme.upper()
        words = cls._THEME_WORDS.get(theme_upper)
        if words is None:
            # Try to find a partial match
            for t, w in cls._THEME_WORDS.items():
                if theme_upper in t.upper() or t.upper() in theme_upper:
                    return w
            return cls._THEME_WORDS[DEFAULT_THEMES[0]]  # Fallback to first theme
        return words
    
    @classmethod
    def get_spangram(cls, theme: str, words: tuple[str, ...]) -> str:
        """
        Get the spangram for a theme - a word that touches two opposite sides.
        For now, returns a theme word if it's long enough, otherwise the longest word.
        """
        # In a real implementation, this would check actual word placement
        theme_upper = theme.upper()
        words_list = [w.upper() for w in words]
        
        # Find the longest word that could be a spangram
        spangram_candidates = [w for w in words_list if len(w) >= 7]
        
        if spangram_candidates:
            return spangram_candidates[0]
        
        # Fallback: return the longest word
        if words_list:
            return max(words_list, key=len)
        
        return "SPANGRAM"
    
    @classmethod
    def get_themes(cls) -> tuple[str, ...]:
        """Get all available themes."""
        return tuple(cls._THEME_WORDS.keys())
    
    @classmethod
    def create_theme(cls, theme_name: str, words: tuple[str, ...]) -> Theme:
        """Create a Theme object from name and words."""
        return Theme(theme_name, words, cls.get_spangram(theme_name, words))
    
    @classmethod
    def validate_theme(cls, theme_name: str) -> bool:
        """Check if a theme exists and has enough words."""
        words = cls.get_theme_words(theme_name)
        return len(words) >= MIN_WORDS_FOR_THEME
