import importlib.util
from pathlib import Path
import unittest
import json
import subprocess
import sys
import random

spec = importlib.util.spec_from_file_location("plan_batch", Path(__file__).parents[1] / "scripts" / "plan_batch.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def row(name="A", gain=12000, remaining=38000):
    return dict(name=name,gain=gain,remaining=remaining)

class TestPlan(unittest.TestCase):
    def test_cap_and_overflow(self):
        p = m.plan(dict(max_runs=50,members=[row(),row("B",9000,280000)]))
        self.assertEqual(p["recommended_runs"],4)
        self.assertEqual(p["projected_effective_total"],74000)
        self.assertEqual(p["projected_overflow_total"],10000)
    def test_resource_limit(self):
        p = m.plan(dict(max_runs=50,members=[row()],resource_limits={"AP":2}))
        self.assertEqual(p["recommended_runs"],2)
        self.assertEqual(p["limiting_factors"],["resource:AP"])
    def test_already_full(self):
        self.assertEqual(m.plan(dict(max_runs=10,members=[row(remaining=0)]))["recommended_runs"],0)
    def test_exact_cap(self):
        p = m.plan(dict(max_runs=10,members=[row(remaining=24000)]))
        self.assertEqual(p["recommended_runs"],2)
        self.assertEqual(p["projected_overflow_total"],0)
    def test_no_more_user_runs(self):
        self.assertEqual(m.plan(dict(max_runs=0,members=[row()]))["recommended_runs"],0)
    def test_invalid(self):
        for data in [dict(max_runs=10,members=[row(remaining=-1)]),dict(max_runs=10,members=[row(gain=0)]),dict(max_runs=10,members=[row(),row()]),dict(max_runs=10,members=[row(remaining=None)])]:
            with self.assertRaises(ValueError):
                m.plan(data)
    def test_shape_errors(self):
        for data in [None, [], {"max_runs": 3, "members": [42]}, {"max_runs": 3, "members": ["A"]}, {"max_runs": True, "members": [row()]}, {"max_runs": 3, "members": [row()], "resource_limits": []}]:
            with self.assertRaises((ValueError, TypeError, KeyError)):
                m.plan(data)

    def test_cli_utf8_and_bad_input(self):
        cmd = [sys.executable, str(Path(__file__).parents[1]/"scripts"/"plan_batch.py"), "-"]
        source = {"max_runs": 5, "members": [row("示例甲🧪")], "resource_limits": {"体力": 3}}
        result = subprocess.run(cmd, input=json.dumps(source, ensure_ascii=False).encode("utf-8"), capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["recommended_runs"], 3)
        for bad in [b"{", b"null", b'{"max_runs": 4, "members": [true]}']:
            result = subprocess.run(cmd, input=bad, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn(b"Traceback", result.stderr)

    def test_rounding_regression(self):
        rng = random.Random(2026)
        for _ in range(250):
            members = [row(str(i), rng.randint(1, 20000), rng.randint(0, 100000)) for i in range(rng.randint(1, 6))]
            user_limit = rng.randint(0, 30)
            budget = rng.randint(0, 30)
            actual = m.plan(dict(max_runs=user_limit,members=members,resource_limits={"AP":budget}))
            expected = 0
            if all(x["remaining"] > 0 for x in members):
                for i in range(1, min(user_limit,budget)+1):
                    expected = i
                    if any(i*x["gain"] >= x["remaining"] for x in members):
                        break
            self.assertEqual(actual["recommended_runs"],expected)
            self.assertEqual(actual["projected_effective_total"],sum(min(expected*x["gain"],x["remaining"]) for x in members))

if __name__=="__main__":
    unittest.main()
