#!/usr/bin/env python3
"""
lint.py - Linter for the Strands puzzle project

Enforces:
1. Every source file lives in exactly one layer directory
2. Imports respect the forward dependency direction
3. No file exceeds 300 lines
4. Uses Python's ast module for parsing
"""

import ast
import sys
from pathlib import Path
from typing import NamedTuple


class Violation(NamedTuple):
    file: str
    line: int
    message: str


# Layer dependencies - each layer can only import from allowed layers
LAYER_IMPORTS = {
    "types": ["types"],
    "config": ["types", "config"],
    "utils": ["utils"],
    "providers": ["types", "config", "utils", "providers"],
    "repo": ["types", "config", "repo"],
    "service": ["types", "config", "repo", "providers", "service"],
    "runtime": ["types", "config", "repo", "service", "providers", "runtime"],
    "ui": ["types", "config", "service", "runtime", "providers", "ui"],
}

LAYERS = set(LAYER_IMPORTS.keys())
ROOT = Path(__file__).parent
SRC_DIR = ROOT / "src"


def get_layer(filepath: Path) -> str | None:
    """Get the layer directory name for a file, or None if not in src/."""
    try:
        rel_path = filepath.relative_to(SRC_DIR)
        parts = rel_path.parts
        if parts and parts[0] in LAYERS:
            return parts[0]
    except ValueError:
        pass
    return None


def get_imported_modules(tree: ast.Module) -> list[str]:
    """Extract all imported module names from an AST."""
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module.split(".")[0])
    return imports


def check_layer_imports(filepath: Path, tree: ast.Module) -> list[Violation]:
    """Check that imports respect layer dependency rules."""
    violations = []
    layer = get_layer(filepath)
    if layer is None:
        return violations

    allowed = LAYER_IMPORTS[layer]
    imports = get_imported_modules(tree)

    for mod_name in imports:
        # Check if this module is in a forbidden layer
        module_path = SRC_DIR / mod_name
        if module_path.exists() and mod_name not in allowed:
            # Find the line number of the import
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    if any(alias.name.startswith(mod_name) for alias in node.names if hasattr(node, 'names')):
                        violations.append(Violation(
                            str(filepath),
                            node.lineno,
                            f"Import '{mod_name}' not allowed in layer '{layer}'. "
                            f"May only import from: {', '.join(allowed)}"
                        ))
                        break

    return violations


def check_file_length(filepath: Path, tree: ast.Module) -> list[Violation]:
    """Check that file doesn't exceed 300 lines."""
    violations = []
    if filepath.suffix == ".py":
        with open(filepath, "r") as f:
            lines = f.readlines()
            if len(lines) > 300:
                violations.append(Violation(
                    str(filepath),
                    len(lines),
                    f"File exceeds 300 lines ({len(lines)} lines)"
                ))
    return violations


def check_source_placement(filepath: Path) -> list[Violation]:
    """Check that source file is in exactly one layer directory."""
    violations = []
    if filepath.suffix != ".py":
        return violations

    try:
        rel_path = filepath.relative_to(SRC_DIR)
        parts = rel_path.parts

        # Must be directly under a layer directory
        if len(parts) < 2:
            return violations

        layer = parts[0]
        if layer not in LAYERS:
            violations.append(Violation(
                str(filepath),
                1,
                f"File '{filepath}' is not in a valid layer directory. "
                f"Must be in one of: {', '.join(sorted(LAYERS))}"
            ))
    except ValueError:
        # Not under src/
        pass

    return violations


def lint_file(filepath: Path) -> list[Violation]:
    """Lint a single Python file."""
    violations = []

    # Check source placement
    violations.extend(check_source_placement(filepath))

    # Parse and check for valid Python
    try:
        with open(filepath, "r") as f:
            source = f.read()
        tree = ast.parse(source)
    except SyntaxError as e:
        violations.append(Violation(
            str(filepath),
            e.lineno or 1,
            f"Syntax error: {e.msg}"
        ))
        return violations

    # Check file length
    violations.extend(check_file_length(filepath, tree))

    # Check imports respect layer rules
    violations.extend(check_layer_imports(filepath, tree))

    return violations


def main() -> int:
    """Run the linter on all Python files in src/."""
    all_violations: list[Violation] = []

    for py_file in SRC_DIR.rglob("*.py"):
        violations = lint_file(py_file)
        all_violations.extend(violations)

    if all_violations:
        print("Linting failed. Violations:")
        print()
        for v in sorted(all_violations, key=lambda x: (x.file, x.line)):
            print(f"{v.file}:{v.line}: {v.message}")
        return 1

    print("Linting passed. All files are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
