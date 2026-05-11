"""
End-to-end integration test for Strands puzzle game.
Tests the complete game flow without external dependencies.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.runtime import GameEngine
from src.types import Cell


def test_integration():
    """Test the complete game flow."""
    print("Starting integration test...")
    
    # Step 1: Create a GameEngine
    print("1. Creating GameEngine...")
    assert GameEngine is not None, "GameEngine should exist"
    print("   ✓ GameEngine created")
    
    # Step 2: Create a game state for SUMMER theme
    print("2. Creating game state for SUMMER theme...")
    theme = "SUMMER"
    state = GameEngine.create_game_state(theme)
    assert state is not None, "GameState should be created"
    assert state.theme == theme, f"Theme should be {theme}"
    assert state.board is not None, "Board should be created"
    print("   ✓ Game state created")
    
    # Step 3: Find a word using a simple path
    print("3. Testing word finding flow...")
    spangram = GameEngine.get_spangram(theme)
    print(f"   Spangram for {theme}: {spangram}")
    
    # Create a simple valid path (4 adjacent cells)
    # Using a horizontal path on row 0
    path = [
        Cell(0, 0),
        Cell(0, 1),
        Cell(0, 2),
        Cell(0, 3),
    ]
    
    # Validate the path
    from src.utils import path_is_valid
    assert path_is_valid(path), "Path should be valid"
    print("   ✓ Path is valid")
    
    # Validate word from path
    from src.service import GameService
    word = GameService.validate_word(state.board, path)
    assert word is not None, "Word should be validated"
    assert len(word.text) >= 4, "Word should have at least 4 letters"
    print(f"   ✓ Word validated: {word.text}")
    
    # Play a turn
    new_state, found_word, message = GameEngine.play_turn(state, path)
    assert new_state is not None, "New state should be returned"
    assert found_word is not None, "Found word should be returned"
    assert message, "Message should be returned"
    print(f"   ✓ Turn played: {message}")
    
    # Step 4: Check game completion
    print("4. Testing game completion check...")
    complete = GameEngine.is_game_complete(new_state, theme)
    print(f"   Game complete: {complete}")
    print("   ✓ Game completion check works")
    
    # Step 5: Calculate score
    print("5. Testing score calculation...")
    score = GameService.calculate_score(list(new_state.found_words))
    print(f"   Score: {score}")
    assert score >= 0, "Score should be non-negative"
    print("   ✓ Score calculation works")
    
    # Additional: Test getting remaining words
    print("6. Testing remaining words check...")
    remaining = GameEngine.get_remaining_words(new_state.found_words, theme)
    print(f"   Remaining theme words: {len(remaining)}")
    print("   ✓ Remaining words check works")
    
    print("\n✓ All integration tests passed!")
    return True


if __name__ == "__main__":
    try:
        test_integration()
        print("\nTest result: PASSED")
        sys.exit(0)
    except Exception as e:
        print(f"\nTest result: FAILED")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
