"""make_break_report_team10.py - build break_report.json (team 09 -> team 10) from the real runs.

break_it.py found no failure on generated campuses, so it did not write break_report.json. This tool writes one with
the same keys break_it.py uses for a failure (seed, params, problems) plus extra fields for a hand-made world.
Every number comes from running the code now or from the saved output files in out/.
  python3 make_break_report_team10.py
"""
import importlib.util, json, os, random, re
import campus, grader
from my_oracle import oracle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


repro = load("repro_parallel_team10.py", "repro")
team10 = load("team10.py", "team10")
fixed = load("team10_fixed.py", "team10_fixed")

CAUSE = ("team10.py lines 158-164 and 136-147: every road returned by edges_from(u) becomes a successor priced with "
         "its OWN time/energy (improve() keeps the cheapest arrival), but the plan only records ('move', v); "
         "campus.validate_plan drives the FIRST road u -> v. With only the first road present, team10 answers correctly.")
FIX = ("When caching edges_from(building) (line 159), keep only the first road to each neighbour "
       "(dict.setdefault(road.to, road)), exactly like campus.validate_plan. No extra calls. "
       "With this change both worlds pass (out/repro_parallel_team10_fixed.txt).")
NOTE = ("Built by hand (repro_parallel_team10.py HandWorld, public World API only). campus.generate_data never creates "
        "parallel roads (one road per direction per building pair; 0 found in %d generated campuses of our break_it runs), "
        "so break_it.py itself cannot trigger this failure.")


def count_parallel():
    """Parallel roads in every campus break_it.py built in our runs (same seeds and params)."""
    total = par = 0
    for start, tries in ((5000, 40), (7000, 300), (9000, 300), (11000, 300), (13000, 300)):
        rng = random.Random(start)
        for t in range(tries):
            params = {"n": rng.choice([40, 60, 80, 110, 140]), "cap": rng.choice([30, 40, 50, 60, 80]),
                      "charger_frac": rng.choice([0.05, 0.08, 0.12, 0.2]),
                      "one_way_frac": rng.choice([0.0, 0.15, 0.3]), "wait_frac": rng.choice([0.0, 0.15, 0.4])}
            d, _ = grader.build(start + t, "hidden", None, params)
            total += 1
            par += sum(len(d.out[u]) - len({e.to for e in d.out[u]}) for u in range(d.n))
    return total, par


def failure_entry(label, make_world, q, max_len, why, hand, n_generated):
    start, goal, battery = q
    w = make_world()
    opt_bf, plan_bf, judged = repro.brute_force_optimum(make_world, start, goal, battery, max_len)
    opt_or = oracle(make_world(), start, goal, battery)
    plan, err = repro.run_solver(team10, make_world(), q)
    verdict, sim = repro.judge(w, q, plan, err, opt_bf)
    ok, cost, msg = sim
    if ok:
        problem = "query 0: returned cost %s vs optimal %s (x%.3f) MISSES CONTRACT" % (cost, opt_bf, cost / opt_bf)
        symptom = "contract missed (CONTRACT optimal)"
    else:
        problem = "query 0: returned %s" % msg
        symptom = "illegal plan" + ("" if opt_bf is None else " although a legal plan exists (optimum %s)" % opt_bf)
    cplan, cerr = repro.run_solver(team10, make_world(parallel=False), q)
    copt, _, _ = repro.brute_force_optimum(lambda: make_world(parallel=False), start, goal, battery, max_len)
    cverdict, csim = repro.judge(make_world(parallel=False), q, cplan, cerr, copt)
    fplan, ferr = repro.run_solver(fixed, make_world(), q)
    fverdict, _ = repro.judge(make_world(), q, fplan, ferr, opt_bf)
    return {
        "seed": None,
        "params": {"hand_made_world": label, "positions": [list(w.pos[u]) for u in w.nodes],
                   "capacity": w.capacity, "chargers": sorted(w.chargers), "speed_max": w.speed_max,
                   "charge_time": w.charge_time, "min_energy_per_meter": w.min_energy_per_meter},
        "problems": [problem],
        "hand_made": True,
        "hand_made_note": NOTE % n_generated,
        "edges_from": {str(u): [list(e) for e in w._out[u]] for u in w.nodes},
        "edge_fields": list(campus.Edge._fields),
        "query": {"start": start, "goal": goal, "battery": battery},
        "team10_plan": [list(a) for a in plan],
        "grader_simulator": list(sim),
        "optimal_cost_brute_force": opt_bf,
        "optimal_plan_brute_force": [list(a) for a in plan_bf] if plan_bf is not None else None,
        "brute_force": "every plan of length <= %d (%s); %d plans judged by campus.validate_plan" % (max_len, why, judged),
        "optimal_cost_my_oracle": opt_or,
        "by_hand": hand,
        "control_without_parallel_road": {"team10_plan": [list(a) for a in cplan] if cplan else cplan,
                                          "grader_simulator": list(csim) if csim else None, "verdict": cverdict},
        "symptom": symptom,
        "cause": CAUSE,
        "suggested_fix": FIX,
        "with_fix": fverdict,
        "reproduce": "py repro_parallel_team10.py team10.py   (self-contained: needs only campus.py, team10.py and this "
                     "script, all in one folder; the optimum is computed there by brute force judged by campus.validate_plan)",
    }


def break_it_run(fname, command, official=False):
    txt = open(os.path.join(OUT, fname)).read()
    ok = len(re.findall(r"-> ok", txt)); broken = len(re.findall(r"BROKEN", txt))
    seeds = [int(s) for s in re.findall(r"seed (\d+) params", txt)]
    q = int(re.search(r"--queries (\d+)", command).group(1)) if "--queries" in command else 3
    run = {"command": command}
    if official:
        run["official"] = True
    run.update({"campuses": ok + broken, "seeds": "%d-%d" % (min(seeds), max(seeds)), "queries": (ok + broken) * q,
                "result": "no failure (%d/%d ok, heuristic check passed on every campus)" % (ok, ok + broken)
                if broken == 0 and "No failure found" in txt else "FAILURE FOUND - see output",
                "output": "out/" + fname})
    return run


def summary(fname):
    return [l for l in open(os.path.join(OUT, fname)).read().splitlines() if l.startswith("SUMMARY")][0]


def main():
    n_generated, n_parallel = count_parallel()
    assert n_parallel == 0, n_parallel
    failures = [failure_entry(label + {"A": " (route changes)", "B": " (battery, charger)"}[label],
                              mk, q, ml, why, hand, n_generated)
                for (label, mk, q, ml, why, hand) in repro.CASES]
    runs = [break_it_run("break_team10_output.txt",
                         "py break_it.py team10.py --oracle my_oracle.py --tries 40", official=True)]
    for s in (7000, 9000, 11000, 13000):
        runs.append(break_it_run("break_team10_extra_s%d_t300_q5.txt" % s,
                                 "py break_it.py team10.py --oracle my_oracle.py --tries 300 --start-seed %d --queries 5" % s))
    runs.append({"command": "py stress.py team10.py --campuses 150 --start-seed 20000",
                 "campuses": 150, "seeds": "20000-20149 (break_it parameter ranges)",
                 "what": "heuristic on EVERY state (building, battery) vs exact cost from a backward Dijkstra; "
                         "15 random queries per campus (any distance, battery 0..cap) vs my_oracle",
                 "result": summary("stress_team10_s20000.txt"), "output": "out/stress_team10_s20000.txt"})
    runs.append({"command": "py stress.py team10.py --campuses 150 --start-seed 30000 --extreme",
                 "campuses": 150, "seeds": "30000-30149",
                 "changes": ["n=20..200", "cap=6..300", "charger_frac=0..1", "one_way_frac up to 0.6",
                             "wait_frac up to 1.0", "speed=0.5..7.5", "charge_time=0..200"],
                 "result": summary("stress_team10_s30000_extreme.txt"),
                 "output": "out/stress_team10_s30000_extreme.txt"})
    runs.append({"command": "py probe_team10_changes.py team10.py", "campuses": 12,
                 "seeds": "7000-7011 (hidden size, n=110)", "queries": 144,
                 "changes": ["charge_time=2.5", "charge_time=20", "6 random other chargers", "capacity=20"],
                 "result": summary("probe_team10_changes.txt"), "output": "out/probe_team10_changes.txt"})
    runs.append({"command": "py repro_parallel_team10.py team10.py",
                 "campuses": "2 hand-made worlds (self-contained script; optimum by brute force over all plans, "
                             "judged by campus.validate_plan)", "queries": 2,
                 "result": "FAIL on both worlds: A cost %s vs optimum %s (contract missed); B illegal plan "
                           "(%s), a legal plan of cost %s exists"
                           % (failures[0]["grader_simulator"][1], failures[0]["optimal_cost_brute_force"],
                              failures[1]["grader_simulator"][2], failures[1]["optimal_cost_brute_force"]),
                 "output": "out/repro_parallel_team10_standalone.txt"})
    runs.append({"command": "py repro_parallel_team10.py team10_fixed.py",
                 "what": "the same two worlds with the suggested one-line fix applied to a copy of team10.py",
                 "result": "%s; %s" % (failures[0]["with_fix"], failures[1]["with_fix"]),
                 "output": "out/repro_parallel_team10_fixed.txt"})
    fx = break_it_run("break_team10_fixed_output.txt",
                      "py break_it.py team10_fixed.py --oracle my_oracle.py --tries 40")
    fx["what"] = "regression check of the suggested fix on generated campuses"
    runs.append(fx)
    report = {
        "breaker": "team 09",
        "target": "team10.py",
        "oracle": "my_oracle.py",
        "oracle_check": "check_oracle.py: 84 campuses, 840 queries, 12600 heuristic states, 0 mismatches. my_oracle.py "
                        "follows campus.validate_plan on parallel roads (only the first road u -> v is usable); on both "
                        "hand-made worlds it agrees with the brute force.",
        "generated_by": "make_break_report_team10.py (written by team 09). NOT written by break_it.py: break_it found no "
                        "failure on generated campuses. Each entry in 'failures' uses break_it.py's keys (seed, params, "
                        "problems) plus extra fields for a hand-made world.",
        "failures": failures,
        "runs": runs,
        "parallel_roads_in_generated_campuses": {"campuses": n_generated, "parallel_roads": n_parallel},
    }
    json.dump(report, open(os.path.join(HERE, "break_report.json"), "w"), indent=1, ensure_ascii=False)
    print("wrote break_report.json:", len(failures), "failures,", len(runs), "runs")


if __name__ == "__main__":
    main()
