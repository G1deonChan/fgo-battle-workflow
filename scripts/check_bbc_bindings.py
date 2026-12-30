"""Check explicit identity bindings in a verified six-slot BBC JSON preset."""
import argparse
import json
import sys


def check(config, required_slots):
    if not isinstance(config, dict):
        raise ValueError("config must be an object")
    if not isinstance(required_slots, (list, tuple)) or any(
        type(x) is not int or not 0 <= x < 6 for x in required_slots
    ) or len(set(required_slots)) != len(required_slots):
        raise ValueError("required slots must be distinct integers 0..5")
    required = set(required_slots)
    bound = set()
    for i in range(6):
        value = config.get(f"servant_{i}_name")
        if value is None:
            continue
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"invalid name in slot {i}; expected null or nonempty string")
        bound.add(i)
    unexpected = sorted(bound - required)
    missing = sorted(required - bound)
    return {
        "ok": not unexpected and not missing,
        "bound_slots": sorted(bound),
        "required_slots": sorted(required),
        "unexpected_bindings": unexpected,
        "missing_bindings": missing,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="BBC JSON file or - for stdin")
    parser.add_argument("--bind", nargs="*", type=int, required=True,
                        help="zero-based slots requiring identity; specify explicitly")
    args = parser.parse_args()
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        if args.input == "-":
            config = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8-sig") as f:
                config = json.load(f)
        result = check(config, args.bind)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, OSError) as exc:
        parser.exit(2, f"Invalid BBC preset: {exc}\n")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
