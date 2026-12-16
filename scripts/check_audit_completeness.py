import re

_ORDER_CALL_RE = re.compile(
    r"\b(?:strategy\.entry|strategy\.exit|strategy\.cancel|strategy\.close_all)\("
)


def extract_input_names(pine_text: str) -> set:
    return set(re.findall(r"(\w+)\s*=\s*input\.\w+\(", pine_text))


def extract_var_names(pine_text: str) -> set:
    return set(
        re.findall(r"^var\s+(?:[\w.]+(?:<[\w.]+>)?\s+)?(\w+)\s*=", pine_text, re.MULTILINE)
    )


def _order_calls(pine_text: str):
    """Yield (1-based line number, full call text), joining multi-line calls."""
    lines = pine_text.split("\n")
    i = 0
    while i < len(lines):
        if _ORDER_CALL_RE.search(lines[i]):
            start = i
            depth = lines[i].count("(") - lines[i].count(")")
            while depth > 0 and i + 1 < len(lines):
                i += 1
                depth += lines[i].count("(") - lines[i].count(")")
            yield start + 1, "\n".join(lines[start : i + 1])
        i += 1


def extract_order_calls(pine_text: str) -> list:
    return [text for _, text in _order_calls(pine_text)]


def missing_order_rows(pine_text: str, audit_text: str) -> list:
    """Pine line numbers of order calls with no `| <line> |` row in the audit."""
    rows = set(re.findall(r"^\| (\d+) \|", audit_text, re.MULTILINE))
    return [number for number, _ in _order_calls(pine_text) if str(number) not in rows]
