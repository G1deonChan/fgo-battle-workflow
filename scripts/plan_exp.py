#!/usr/bin/env python3
"""Offline EXP inventory and bounded run estimate using verified, normalized records."""
import argparse
import json
import sys

def number(v, name, minimum=0):
    if type(v) is not int or v < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return v

def plan(data):
    if not isinstance(data, dict):
        raise ValueError("expected an object")
    cid = number(data["collection_no"], "collection_no", 1)
    current = number(data["current_total_exp"], "current_total_exp")
    goal = number(data["goal_total_exp"], "goal_total_exp")
    if goal < current:
        raise ValueError("goal_total_exp below current_total_exp")
    locations = data["allowed_locations"]
    if not isinstance(locations, list) or not locations or any(not isinstance(x,str) or not x for x in locations):
        raise ValueError("allowed_locations must be a nonempty list")
    stacks = data["inventory"]
    if not isinstance(stacks, list):
        raise ValueError("inventory must be a list")
    seen = set()
    usable = 0
    cards = 0
    excluded = 0
    for row in stacks:
        if not isinstance(row,dict):
            raise ValueError("inventory row must be an object")
        key = row["stack_key"]
        if not isinstance(key,str) or not key or key in seen:
            raise ValueError("stack_key must be unique and nonempty")
        seen.add(key)
        count = number(row["count"], "count")
        if (row.get("category") != "combineMaterial" or row.get("is_exp_card") is not True
            or row.get("location") not in locations or row.get("available") is not True):
            excluded += count
            continue
        unit = number(row["effective_exp_each"], "effective_exp_each", 1)
        usable += unit * count
        cards += count
    needed = goal - current
    deficit = max(0,needed-usable)
    result = dict(collection_no=cid,needed_exp=needed,usable_inventory_exp=usable,
                  usable_card_count=cards,excluded_card_count=excluded,deficit_exp=deficit)
    gain = data.get("verified_exp_per_clear")
    limit = number(data["max_runs"],"max_runs")
    if deficit==0:
        result.update(estimated_runs_needed=0,recommended_runs=0,projected_deficit_exp=0)
    elif gain is None:
        result.update(estimated_runs_needed=None,recommended_runs=0,projected_deficit_exp=deficit,
                      warning="No verified EXP per clear; measure before planning.")
    else:
        gain=number(gain,"verified_exp_per_clear",1)
        runs=(deficit+gain-1)//gain
        chosen=min(runs,limit)
        result.update(estimated_runs_needed=runs,recommended_runs=chosen,
                      projected_deficit_exp=max(0,deficit-gain*chosen),
                      warning="Estimate depends on measured drop mix; recheck inventory and actual progress.")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("input");a=p.parse_args()
    for stream in (sys.stdin,sys.stdout,sys.stderr):
        if hasattr(stream,"reconfigure"):stream.reconfigure(encoding="utf-8")
    try:
        if a.input=="-":d=json.load(sys.stdin)
        else:
            with open(a.input,encoding="utf-8") as f:d=json.load(f)
        print(json.dumps(plan(d),ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,OSError) as e:p.exit(2,f"Invalid EXP plan: {e}\n")
if __name__=="__main__": main()
