#!/usr/bin/env python3
"""Tests for schemas' own checks in `custom/checks.py`.

python3 tools/ready/custom/test/test_checks.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import core  # noqa: E402

checks = core.load_custom()


def reached(paths):
    return [check.name for check in checks.CHECKS if core.covered(check, paths)]


class CheckTests(unittest.TestCase):
    """57 the checks moved from tools/ready_repo.py run on what they ran on before."""

    # 57 python changes are linted and formatted
    def test_python_runs_ruff_and_format(self):
        self.assertEqual(reached(["tools/validate.py"])[:2], ["ruff", "format"])
        self.assertEqual(reached(["ruff.toml"]), ["ruff"])

    # 57 a schema, example or case change validates every case
    def test_schemas_and_cases_run_validation(self):
        for path in ("schema/map.json", "examples/a.json", "tests/valid/a.json", "tools/validate.py"):
            with self.subTest(path):
                self.assertIn("valid cases pass", reached([path]))
                self.assertIn("invalid cases fail", reached([path]))

    # 57 validation waits for lint and runs in the unit part
    def test_validation_is_unit_and_waits(self):
        unit = [check for check in checks.CHECKS if check.part == "unit"]
        self.assertEqual([check.name for check in unit], ["valid cases pass", "invalid cases fail"])
        self.assertTrue(all(check.waits and check.tool == "jsonschema" for check in unit))

    # 57 a pack script change reaches only ruff and format
    def test_other_python_reaches_only_ruff(self):
        self.assertEqual(reached(["tools/pack-mapszip.py"]), ["ruff", "format"])


if __name__ == "__main__":
    unittest.main()
