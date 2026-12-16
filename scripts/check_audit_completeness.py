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


def extract_order_calls(pine_text: str) -> list:
    # Some calls (e.g. the confirmed-close Trade 2 entry) span several
    # physical lines, with trailing args like `comment="..."` on a
    # continuation line — join lines until parens balance, so those
    # arguments aren't silently dropped.
    lines = pine_text.split("\n")
    calls = []
    i = 0
    while i < len(lines):
        if _ORDER_CALL_RE.search(lines[i]):
            buf = [lines[i]]
            depth = lines[i].count("(") - lines[i].count(")")
            while depth > 0 and i + 1 < len(lines):
                i += 1
                buf.append(lines[i])
                depth += lines[i].count("(") - lines[i].count(")")
            calls.append("\n".join(buf))
        i += 1
    return calls
