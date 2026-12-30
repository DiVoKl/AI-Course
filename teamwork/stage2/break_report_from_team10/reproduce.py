"""Reproduce the Team 09/10 comparison in an isolated output directory.
Copy this file next to the original Part B tools and all four team files.
Run: python reproduce.py 7173 7337
"""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PARAMS = {"robots": 2, "orders": 18, "tightness": 1.0, "downs": 1,
          "campus": {"cap": 40, "charger_frac": 0.05, "one_way_frac": 0.3}}
CASES = {7173: 17, 7337: 15}


def compare(seed):
    missed = CASES[seed]
    required = ["break_it_b.py", "grader_b.py", "team09.py", "team09_b.py",
                "team10.py", "team10_b.py"]
    missing = [f for f in required if not (HERE/f).is_file()]
    if missing:
        raise SystemExit("Place this file in the Part B folder. Missing: " + ", ".join(missing))
    out = Path(tempfile.mkdtemp(prefix=f"rerun_{seed}_", dir=str(HERE)))
    print("Output:", out, flush=True)
    common = ["--params", json.dumps(PARAMS, separators=(",", ":"))]

    def run(script, team, *flags):
        cmd = [sys.executable, str(HERE/script), str(HERE/team), *flags, *common]
        print("Running", script, team, *flags, flush=True)
        subprocess.run(cmd, cwd=str(out), check=True)

    run("break_it_b.py", "team09_b.py", "--start-seed", str(seed), "--tries", "1")
    found = out/"break_report_b.json"
    rows = []
    for team in ["team09_b.py", "team10_b.py"]:
        name = "results_" + Path(team).stem + ".json"
        run("grader_b.py", team, "--seeds", str(seed), "--mode", "dynamic",
            "--show", "--no-open", "--out", name)
        day = json.loads((out/name).read_text(encoding="utf-8"))["days"][0]
        if (day["seed"],day["mode"],day["size"],day["params"]) != (seed,"dynamic","public",PARAMS):
            raise SystemExit("Different test settings. Check the course tools.")
        r = day["runs"][0]
        rows.append(r)
        print(team, "cost", r.get("official_cost"), "missed", r.get("missed"), flush=True)
    if not found.is_file():
        raise SystemExit("The break tool did not reproduce the failure. Review the two results.")
    b = json.loads(found.read_text(encoding="utf-8"))
    if b["seed"] != seed or b["params"] != PARAMS or f"orders never delivered: [{missed}]" not in b["problems"]:
        raise SystemExit("Different break result. Inspect the JSON.")
    for r in rows:
        if (r.get("status") != "ok" or not r["valid"] or not r["check_ok"]
                or r["stranded"] or r["schedule_error"] or r["schedule_over"]
                or r["router"]["errors"] or r["warnings"]
                or any(e["over"] or e["error"] for e in r["replans"])):
            raise SystemExit("Unexpected issue. Inspect the grader output.")
    if rows[0]["missed"] != [missed] or rows[1]["missed"]:
        raise SystemExit("Results differ from the documented case.")
    print(f"Confirmed: Team 09 missed order {missed}. Team 10 delivered all 18.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seeds", nargs="*", type=int, help="7173 or 7337 (default: both)")
    args = parser.parse_args()
    for value in args.seeds or CASES:
        if value not in CASES:
            parser.error("Supported seeds: 7173, 7337")
        compare(value)
