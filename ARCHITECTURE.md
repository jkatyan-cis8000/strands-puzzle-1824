# ARCHITECTURE.md

Written by team-lead before spawning teammates. This is the shared blueprint —
teammates read it to understand what they are building and how their module fits.
Update it when the structure changes; do not let it drift from the actual code.

## Module Structure

- src/types/__init__.py: Core types (Letter, Board, Word, GameState, Theme)
- src/config/__init__.py: Configuration (GRID_ROWS, GRID_COLS, HINT_THRESHOLD)
- src/repo/__init__.py: Word repository with themed words and spangram selection
- src/service/__init__.py: Game service - word finding, validation, hint logic
- src/providers/__init__.py: RNG provider for board generation
- src/utils/__init__.py: Helper utilities (pathfinding, adjacency)
- src/runtime/__init__.py: Game engine - main loop, state management
- src/ui/__init__.py: CLI interface for user interaction

## Interfaces

**Types (types/__init__.py)**:
- `Letter(row: int, col: int, char: str)` - single board cell
- `Board(grid: List[List[Letter]])` - 6x8 grid of letters
- `Word(text: str, cells: List[Letter], is_theme: bool, is_spangram: bool)`
- `GameState(board: Board, found_words: List[Word], theme: str)`

**Repo (repo/__init__.py)**:
- `WordRepository.get_random_themed_words(theme: str, count: int) -> List[str]`
- `WordRepository.select_spangram(theme: str, theme_words: List[str]) -> str`
- `WordRepository.get_all_themes() -> List[str]`

**Service (service/__init__.py)**:
- `GameService.find_words(board: Board, theme_words: List[str]) -> List[Word]`
- `GameService.validate_word(board: Board, path: List[Cell]) -> Word | None`
- `GameService.check_hint_unlock(found_words: List[Word]) -> bool`

**Providers (providers/__init__.py)**:
- `RandomProvider.shuffle(items: List[T]) -> List[T]`
- `RandomProvider.get_random_char() -> str`

**Utils (utils/__init__.py)**:
- `find_adjacent_cells(row: int, col: int) -> List[Cell]`
- `validate_path(board: Board, path: List[Cell]) -> bool`

**Runtime (runtime/__init__.py)**:
- `GameEngine.play_game(theme: str) -> GameState`
- `GameEngine.generate_board(theme: str) -> Board`

**UI (ui/__init__.py)**:
- `CLIClient.play_game() -> None`
- `CLIClient.display_board(board: Board, found_words: List[Word]) -> None`
- `CLIClient.parse_input(input_str: str) -> List[Cell] | None`

## Shared Data Structures

**Board Representation**:
```
- 6 rows x 8 columns
- Each cell: {row, col, char}
- Cells indexed 0-5 (rows) x 0-7 (cols)
```

**Word Path Format**:
```
- List of (row, col) tuples
- Adjacent cells must be neighbors (8 directions)
- Path can change direction
```

**Game State**:
```
- Found words list with theme/non-theme tracking
- Spangram identified and highlighted yellow
- Theme words highlighted blue
- Hint counter every 3 non-theme words
```

## External Dependencies

- Python 3.10+ standard library only (no external deps)
- Uses: random, typing, itertools, collections
