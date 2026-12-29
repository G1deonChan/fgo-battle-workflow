#!/usr/bin/env python3
"""Review a confirmed farming task from sanitized, offline observations only."""
import argparse
import json
import sys

def integer(v, name, min_value=0):
    if type(v) is not int or v < min_value:
        raise ValueError(name + " must be an integer >= " + str(min_value))
    return v

def assess(d):
    if not isinstance(d, dict):
        raise ValueError("observation must be an object")
    for key in ("expected_task", "observed_task"):
        if not isinstance(d.get(key), str) or not d[key]:
            raise ValueError(key + " is required")
    status = d["status"]
    if status not in {"running","stopped","completed","failed","unknown"}:
        raise ValueError("unknown status")
    requested = integer(d["requested"], "requested")
    completed = integer(d["completed"], "completed")
    if completed > requested:
        raise ValueError("completed exceeds requested; reconcile counters")
    remaining = requested - completed
    result = {"remaining": remaining, "action": "review", "alerts": []}
    alerts = result["alerts"]
    # Identity, authorization and evidence constrain all later decisions.
    if d["expected_task"] != d["observed_task"]:
        alerts.append("different_task"); return result
    if d.get("manual_stop") is not False:
        result["action"] = "hold"; alerts.append("manual_stop_or_unknown"); return result
    if d.get("completion_verified") is not True:
        alerts.append("unverified_completion_counter"); return result
    if remaining == 0:
        if status == "running":
            alerts.append("goal_reached_but_running"); return result
        result["action"] = "done"; return result
    if status == "running":
        result["action"] = "observe_only"
        # Silence and stalled progress are independent diagnostic signals.
        for age_key, limit_key, alarm in (
            ("log_age_s","log_limit_s","no_new_log"),
            ("clear_age_s","clear_limit_s","no_new_clear"),
        ):
            age, limit = d.get(age_key), d.get(limit_key)
            if age is not None and limit is not None:
                if integer(age, age_key) >= integer(limit, limit_key, 1):
                    alerts.append(alarm)
        return result
    if d.get("monitor_only") is True:
        result["action"] = "hold"; alerts.append("monitor_only"); return result
    if status == "unknown" or d.get("observation_fresh") is not True:
        alerts.append("fresh_live_state_required"); return result
    cause = d.get("cause")
    if cause in {"quest_closed","goal_cancelled","budget_exhausted","user_takeover"}:
        result["action"] = "hold"; alerts.append(cause); return result
    if cause not in {"support_missing","scheduler","client_error","network","inventory_full","bond_cap","batch_finished"}:
        alerts.append("unresolved_stop_cause"); return result
    if d.get("cause_resolved") is not True:
        alerts.append("unresolved_" + cause); return result
    if d.get("resume_authorized") is not True or d.get("safe_screen") is not True:
        alerts.append("authorization_or_screen_uncertain"); return result
    if d.get("controller_idle") is not True:
        alerts.append("controller_ownership_uncertain"); return result
    if d.get("resource_verified") is not True:
        alerts.append("resource_budget_unverified"); return result
    cap = integer(d["next_batch_limit"], "next_batch_limit")
    if cap == 0:
        result["action"] = "hold"; alerts.append("no_safe_runs"); return result
    result["next_runs"] = min(cap, remaining)
    result["action"] = "trial_review" if d.get("first_battle_verified") is not True else "resume_review"
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    a=p.parse_args()
    for s in (sys.stdin,sys.stdout,sys.stderr):
        if hasattr(s,"reconfigure"): s.reconfigure(encoding="utf-8")
    try:
        if a.input=="-": d=json.load(sys.stdin)
        else:
            with open(a.input,encoding="utf-8") as f: d=json.load(f)
        print(json.dumps(assess(d),ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,OSError) as e:
        p.exit(2,"Invalid observation: "+str(e)+"\n")
if __name__=="__main__": main()
