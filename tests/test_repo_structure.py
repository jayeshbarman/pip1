import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_DIRS = [
    "reference/pine", "config/schema", "scripts", "tests",
    "docs/architecture", "docs/pine-audit",
    "docs/superpowers/specs", "docs/superpowers/plans",
]
REQUIRED_FILES = [".gitignore", "README.md", "requirements.txt"]


def test_required_directories_exist():
    missing = [d for d in REQUIRED_DIRS if not os.path.isdir(os.path.join(ROOT, d))]
    assert missing == []


def test_required_files_exist():
    missing = [f for f in REQUIRED_FILES if not os.path.isfile(os.path.join(ROOT, f))]
    assert missing == []
