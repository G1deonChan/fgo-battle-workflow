#!/usr/bin/env python3
"""Plan a bounded FGO farming batch from verified per-member bond gain."""
import argparse
import json
import sys

def positive_int(value, field, allow_zero=False):
    if type(value) is not int or value < (0 if allow_zero else 1):
        raise ValueError(f"{field}: expected {'nonnegative' if allow_zero else 'positive'} integer")
    return value

def plan(data):
    if not isinstance(data, dict):
        raise ValueError("plan must be an object")
    limit = positive_int(data["max_runs"], "max_runs", True)
    resources = data.get("resource_limits", {})
    if not isinstance(resources, dict):
        raise ValueError("resource_limits must be an object")
    limits = {"user_runs": limit}
    for name, value in resources.items():
        limits[f"resource:{name}"] = positive_int(value, name, True)
    members = data["members"]
    if not isinstance(members, list) or not 1 <= len(members) <= 6:
        raise ValueError("members must contain 1-6 owned servants; omit support")
    normalized = []
    names = set()
    for member in members:
        if not isinstance(member, dict):
            raise ValueError("each member must be an object")
        name = member["name"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("member names must be non-empty and unique")
        names.add(name)
        gain = positive_int(member["gain"], name + " gain")
        remaining = positive_int(member["remaining"], name + " remaining", True)
        next_cap = (remaining + gain - 1) // gain
        limits[f"bond:{name}"] = next_cap
        normalized.append((name, gain, remaining, next_cap))
    runs = min(limits.values())
    per_member = []
    for name, gain, remaining, next_cap in normalized:
        nominal = runs * gain
        actual = min(nominal, remaining)
        per_member.append({
            "name": name, "runs_to_cap": next_cap,
            "effective_gain": actual, "overflow": nominal - actual,
            "remaining_after": remaining - actual
        })
    return {
        "recommended_runs": runs,
        "limiting_factors": [key for key, n in limits.items() if n == runs],
        "projected_effective_total": sum(x["effective_gain"] for x in per_member),
        "projected_overflow_total": sum(x["overflow"] for x in per_member),
        "members": per_member,
        "warning": "Planning only: re-check actual results, resources and party before starting another batch."
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="JSON input file or -")
    a = p.parse_args()
    # The JSON interchange format is UTF-8, including redirected Windows pipes.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        if a.input == "-":
            data = json.load(sys.stdin)
        else:
            with open(a.input, encoding="utf-8") as f:
                data = json.load(f)
        print(json.dumps(plan(data), ensure_ascii=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        p.exit(2, f"Invalid plan: {exc}\n")

if __name__ == "__main__":
    main()
