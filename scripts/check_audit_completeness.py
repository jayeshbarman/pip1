import re


def extract_input_names(pine_text: str) -> set:
    return set(re.findall(r"(\w+)\s*=\s*input\.\w+\(", pine_text))


def extract_order_calls(pine_text: str) -> list:
    pattern = re.compile(
        r"^.*\b(?:strategy\.entry|strategy\.exit|strategy\.cancel|strategy\.close_all)\(.*$",
        re.MULTILINE,
    )
    return pattern.findall(pine_text)
