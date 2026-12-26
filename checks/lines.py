"""Count code lines for single-file APIs, including imports and local helpers."""
import ast
import io
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = [
    ("level_ancestor_ladder", "level_ancestor", 41, 28),
    ("red_black_tree", "regroup_tree", 101, 53),
    ("segment_tree_beats", "beats", 55, 43),
    ("strassen", "strassen", 43, 25),
]


def lines(file):
    source = file.read_text(encoding="utf-8")
    included = set()
    for node in ast.parse(source).body:
        # These four pairs contain all dependencies at module scope.
        # Exclude example drivers and the RegroupTree check function.
        if isinstance(node, ast.If) or getattr(node, "name", None) == "check":
            continue
        included.update(range(node.lineno, node.end_lineno+1))
        for body in ast.walk(node):
            if isinstance(body, ast.Expr) and isinstance(body.value, ast.Constant):
                if isinstance(body.value.value, str):
                    included.difference_update(range(body.lineno, body.end_lineno+1))
    ignored = {tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT, tokenize.NEWLINE,
               tokenize.NL, tokenize.ENDMARKER}
    return len({tok.start[0] for tok in tokenize.generate_tokens(io.StringIO(source).readline)
                if tok.type not in ignored and tok.start[0] in included})


if __name__ == "__main__":
    for old, new, before, after in PAIRS:
        a = lines(ROOT / "baselines" / f"{old}.py")
        b = lines(ROOT / "methods" / f"{new}.py")
        print(f"{old} -> {new}: {a} -> {b} lines")
        if (a, b) != (before, after):
            raise SystemExit("Measured counts differ from the README")
