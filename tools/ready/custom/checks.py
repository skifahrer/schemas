"""Schemas' own checks: ruff, then every example and test case validated."""

from core import Check

RUFF = "ruff==0.16.10"
CASES = ("schema/*", "examples/*", "tests/*", "tools/validate.py")

CHECKS = [
    Check("ruff", ["ruff", "check", "."], covers=("*.py", "ruff.toml"), tool=RUFF),
    Check("format", ["ruff", "format", "--check"], covers=("*.py",), tool=RUFF, on_paths=True),
    Check(
        "valid cases pass",
        ["sh", "-c", "python3 tools/validate.py examples/* tests/valid/*"],
        covers=CASES,
        tool="jsonschema",
        waits=True,
        part="unit",
    ),
    Check(
        "invalid cases fail",
        ["sh", "-c", "python3 tools/validate.py --expect-invalid tests/invalid/*"],
        covers=CASES,
        tool="jsonschema",
        waits=True,
        part="unit",
    ),
]
