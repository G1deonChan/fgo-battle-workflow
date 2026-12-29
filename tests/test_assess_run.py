import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("assess_run",Path(__file__).parents[1]/"scripts"/"assess_run.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def row(**kw):
    d=dict(expected_task="example",observed_task="example",status="stopped",requested=40,completed=23,manual_stop=False,completion_verified=True,observation_fresh=True,cause="batch_finished",cause_resolved=True,resume_authorized=True,safe_screen=True,controller_idle=True,resource_verified=True,next_batch_limit=20,first_battle_verified=True)
    d.update(kw); return d
class TestAssess(unittest.TestCase):
    def test_remaining(self):
        r=m.assess(row())
        self.assertEqual((r["action"],r["next_runs"]),("resume_review",17))
    def test_manual_stop(self):
        self.assertEqual(m.assess(row(manual_stop=True))["action"],"hold")
    def test_task_mismatch(self):
        self.assertEqual(m.assess(row(observed_task="other"))["action"],"review")
    def test_counters_not_verified(self):
        self.assertNotIn("next_runs",m.assess(row(completion_verified=False)))
    def test_running_log_and_clear_independent(self):
        r=m.assess(row(status="running",log_age_s=10,log_limit_s=60,clear_age_s=600,clear_limit_s=300))
        self.assertEqual(r["alerts"],["no_new_clear"])
        self.assertEqual(r["action"],"observe_only")
        r=m.assess(row(status="running",log_age_s=90,log_limit_s=60,clear_age_s=30,clear_limit_s=300))
        self.assertEqual(r["alerts"],["no_new_log"])
    def test_missing_state(self):
        self.assertEqual(m.assess(row(first_battle_verified=False))["action"],"trial_review")
        self.assertNotIn("next_runs",m.assess(row(controller_idle=None)))
        self.assertNotIn("next_runs",m.assess(row(cause="support_missing",cause_resolved=False)))
    def test_budget_and_overrun(self):
        self.assertEqual(m.assess(row(next_batch_limit=3))["next_runs"],3)
        self.assertEqual(m.assess(row(next_batch_limit=0))["action"],"hold")
        with self.assertRaises(ValueError): m.assess(row(completed=41))
    def test_complete(self):
        self.assertEqual(m.assess(row(completed=40))["action"],"done")
        self.assertEqual(m.assess(row(completed=40,status="running"))["action"],"review")
    def test_closed(self):
        self.assertEqual(m.assess(row(cause="quest_closed"))["action"],"hold")

    def test_monitor_only(self):
        r=m.assess(row(monitor_only=True))
        self.assertEqual(r['action'],'hold')
        self.assertNotIn('next_runs',r)
        self.assertEqual(m.assess(row(monitor_only=True,status='running'))['action'],'observe_only')
        self.assertEqual(m.assess(row(monitor_only=True,completed=40))['action'],'done')
