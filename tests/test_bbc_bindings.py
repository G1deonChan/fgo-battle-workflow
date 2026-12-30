import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).parents[1] / "scripts" / "check_bbc_bindings.py"
spec = importlib.util.spec_from_file_location("check_bbc_bindings", SCRIPT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class TestBindings(unittest.TestCase):
    def test_only_combat_slots(self):
        config = {f"servant_{i}_name": "Member" if i < 3 else None for i in range(6)}
        self.assertTrue(m.check(config, [0, 1, 2])["ok"])

    def test_six_names_cannot_pass_three_slots(self):
        config = {f"servant_{i}_name": "Member" for i in range(6)}
        result = m.check(config, [0, 1, 2])
        self.assertFalse(result["ok"])
        self.assertEqual(result["unexpected_bindings"], [3, 4, 5])

    def test_front_passenger_and_rear_swap(self):
        config = {"servant_0_name": "DPS", "servant_1_name": None,
                  "servant_2_name": "Support", "servant_4_name": "Swap helper"}
        self.assertTrue(m.check(config, [0, 2, 4])["ok"])
        self.assertEqual(m.check(config, [0, 2])["unexpected_bindings"], [4])
        self.assertEqual(m.check(config, [0, 2, 3])["missing_bindings"], [3])

    def test_only_ce_support(self):
        config = {"servant_0_name": "DPS", "assistIdx": 2, "assistMode": "CE only"}
        self.assertTrue(m.check(config, [0])["ok"])

    def test_invalid(self):
        for required in [[True], [6], [-1], [0, 0], ["0"]]:
            with self.assertRaises(ValueError):
                m.check({}, required)
        for config in [None, [], {"servant_0_name": 12}, {"servant_0_name": ""}]:
            with self.assertRaises(ValueError):
                m.check(config, [0])

    def test_cli_and_read_only(self):
        command = [sys.executable, str(SCRIPT), "-", "--bind", "0"]
        for config, code in [({"servant_0_name": "示例"}, 0),
                             ({"servant_0_name": "示例", "servant_4_name": "乘客"}, 1)]:
            result = subprocess.run(command, input=json.dumps(config).encode("utf-8"),
                                    capture_output=True)
            self.assertEqual(result.returncode, code, result.stderr)
            self.assertEqual(json.loads(result.stdout)["ok"], code == 0)
