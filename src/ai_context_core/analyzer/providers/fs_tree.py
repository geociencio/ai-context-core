"""Project structure visualization (deterministic, Python-only)."""

import os
import pathlib


def generate_tree_optimized(project_path: pathlib.Path) -> str:
    """Return a deterministic, indented project tree.

    The external ``tree`` binary is intentionally not used: its box-drawing
    output differs from the portable Python renderer, which made local and CI
    golden reports diverge. Keeping one renderer guarantees deterministic
    artifacts on every platform.

    Args:
        project_path: Project root.

    Returns:
        The rendered tree, starting with ``./``.
    """
    return _generate_tree(project_path)


def _generate_tree(project_path: pathlib.Path) -> str:
    """Render an indented tree using only the standard library."""
    tree_lines = ["./"]
    for root, dirs, files in os.walk(project_path):
        depth = root[len(str(project_path)) :].count(os.sep)
        if depth > 4:
            continue
        sorted_dirs = sorted(d for d in dirs if not d.startswith((".", "_")))
        dirs[:] = sorted_dirs
        indent = "    " * depth
        rel_root = os.path.relpath(root, project_path)
        if rel_root != ".":
            tree_lines.append(f"{indent}{os.path.basename(root)}/")
        f_indent = "    " * (depth + 1)
        for i, file in enumerate(sorted(files)[:8]):
            if i == 7 and len(files) > 8:
                tree_lines.append(f"{f_indent}... (+{len(files) - 8} more)")
                break
            tree_lines.append(f"{f_indent}{file}")
    return "\n".join(tree_lines)
