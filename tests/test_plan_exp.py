import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("plan_exp",Path(__file__).parents[1]/"scripts"/"plan_exp.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def card(k,**kw):
    d=dict(stack_key=k,count=10,category="combineMaterial",is_exp_card=True,location="main",available=True,effective_exp_each=100)
    d.update(kw);return d
def row(**kw):
    d=dict(collection_no=999,current_total_exp=1000,goal_total_exp=5000,allowed_locations=["main"],inventory=[card("a")],verified_exp_per_clear=700,max_runs=20)
    d.update(kw);return d
class TestExp(unittest.TestCase):
    def test_ceiling(self):
        x=m.plan(row())
        self.assertEqual((x["needed_exp"],x["usable_inventory_exp"],x["estimated_runs_needed"]),(4000,1000,5))
    def test_limit(self):
        x=m.plan(row(max_runs=2))
        self.assertEqual((x["recommended_runs"],x["projected_deficit_exp"]),(2,1600))
    def test_exp_only(self):
        x=m.plan(row(inventory=[card("a"),card("b",category="statusUp"),card("c",is_exp_card=False),card("d",location="archive"),card("e",available=False)]))
        self.assertEqual((x["usable_card_count"],x["excluded_card_count"]),(10,40))
    def test_duplicate(self):
        with self.assertRaises(ValueError):m.plan(row(inventory=[card("a"),card("a")]))
    def test_unknown_yield(self):
        x=m.plan(row(verified_exp_per_clear=None))
        self.assertIsNone(x["estimated_runs_needed"]);self.assertEqual(x["recommended_runs"],0)
    def test_no_more_runs_needed(self):
        x=m.plan(row(goal_total_exp=1500))
        self.assertEqual((x["estimated_runs_needed"],x["recommended_runs"]),(0,0))
    def test_invalid(self):
        for data in [row(goal_total_exp=0),row(inventory=[card("a",count=-1)]),row(verified_exp_per_clear=0),row(collection_no=True)]:
            with self.assertRaises(ValueError):m.plan(data)
