{
 "breaker": "team 09",
 "target": "team10.py",
 "oracle": "my_oracle.py",
 "oracle_check": "check_oracle.py: 84 campuses, 840 queries, 12600 heuristic states, 0 mismatches. my_oracle.py follows campus.validate_plan on parallel roads (only the first road u -> v is usable); on both hand-made worlds it agrees with the brute force.",
 "generated_by": "make_break_report_team10.py (written by team 09). NOT written by break_it.py: break_it found no failure on generated campuses. Each entry in 'failures' uses break_it.py's keys (seed, params, problems) plus extra fields for a hand-made world.",
 "failures": [
  {
   "seed": null,
   "params": {
    "hand_made_world": "A (route changes)",
    "positions": [
     [
      0,
      0
     ],
     [
      150,
      0
     ],
     [
      300,
      0
     ]
    ],
    "capacity": 30,
    "chargers": [],
    "speed_max": 2.0,
    "charge_time": 6,
    "min_energy_per_meter": 0.04
   },
   "problems": [
    "query 0: returned cost 475 vs optimal 200 (x2.375) MISSES CONTRACT"
   ],
   "hand_made": true,
   "hand_made_note": "Built by hand (repro_parallel_team10.py HandWorld, public World API only). campus.generate_data never creates parallel roads (one road per direction per building pair; 0 found in 1240 generated campuses of our break_it runs), so break_it.py itself cannot trigger this failure.",
   "edges_from": {
    "0": [
     [
      1,
      150,
      400,
      6
     ],
     [
      1,
      150,
      75,
      6
     ],
     [
      2,
      300,
      200,
      12
     ]
    ],
    "1": [
     [
      2,
      150,
      75,
      6
     ]
    ],
    "2": []
   },
   "edge_fields": [
    "to",
    "length",
    "time",
    "energy"
   ],
   "query": {
    "start": 0,
    "goal": 2,
    "battery": 30
   },
   "team10_plan": [
    [
     "move",
     1
    ],
    [
     "move",
     2
    ]
   ],
   "grader_simulator": [
    true,
    475,
    "ok"
   ],
   "optimal_cost_brute_force": 200,
   "optimal_plan_brute_force": [
    [
     "move",
     2
    ]
   ],
   "brute_force": "every plan of length <= 5 (no charger, so the battery never goes up and every move costs >= 6: at most 30 // 6 = 5 actions); 17 plans judged by campus.validate_plan",
   "optimal_cost_my_oracle": 200,
   "by_hand": "by hand: [move 2] = 200; [move 1, move 2] = 400 (first road 0->1) + 75 = 475. Optimum 200.",
   "control_without_parallel_road": {
    "team10_plan": [
     [
      "move",
      2
     ]
    ],
    "grader_simulator": [
     true,
     200,
     "ok"
    ],
    "verdict": "OK (cost 200 = optimum)"
   },
   "symptom": "contract missed (CONTRACT optimal)",
   "cause": "team10.py lines 158-164 and 136-147: every road returned by edges_from(u) becomes a successor priced with its OWN time/energy (improve() keeps the cheapest arrival), but the plan only records ('move', v); campus.validate_plan drives the FIRST road u -> v. With only the first road present, team10 answers correctly.",
   "suggested_fix": "When caching edges_from(building) (line 159), keep only the first road to each neighbour (dict.setdefault(road.to, road)), exactly like campus.validate_plan. No extra calls. With this change both worlds pass (out/repro_parallel_team10_fixed.txt).",
   "with_fix": "OK (cost 200 = optimum)",
   "reproduce": "py repro_parallel_team10.py team10.py   (self-contained: needs only campus.py, team10.py and this script, all in one folder; the optimum is computed there by brute force judged by campus.validate_plan)"
  },
  {
   "seed": null,
   "params": {
    "hand_made_world": "B (battery, charger)",
    "positions": [
     [
      0,
      0
     ],
     [
      100,
      0
     ]
    ],
    "capacity": 20,
    "chargers": [
     0
    ],
    "speed_max": 2.0,
    "charge_time": 6,
    "min_energy_per_meter": 0.04
   },
   "problems": [
    "query 0: returned action 0: battery 4 is not enough for 9"
   ],
   "hand_made": true,
   "hand_made_note": "Built by hand (repro_parallel_team10.py HandWorld, public World API only). campus.generate_data never creates parallel roads (one road per direction per building pair; 0 found in 1240 generated campuses of our break_it runs), so break_it.py itself cannot trigger this failure.",
   "edges_from": {
    "0": [
     [
      1,
      100,
      50,
      9
     ],
     [
      1,
      100,
      50,
      4
     ]
    ],
    "1": []
   },
   "edge_fields": [
    "to",
    "length",
    "time",
    "energy"
   ],
   "query": {
    "start": 0,
    "goal": 1,
    "battery": 4
   },
   "team10_plan": [
    [
     "move",
     1
    ]
   ],
   "grader_simulator": [
    false,
    0,
    "action 0: battery 4 is not enough for 9"
   ],
   "optimal_cost_brute_force": 80,
   "optimal_plan_brute_force": [
    [
     "charge"
    ],
    [
     "charge"
    ],
    [
     "charge"
    ],
    [
     "charge"
    ],
    [
     "charge"
    ],
    [
     "move",
     1
    ]
   ],
   "brute_force": "every plan of length <= 17 (building 1 has no roads out, so a plan has at most 1 move; before it the robot is at 0 and can charge at most capacity - battery = 16 times: at most 17 actions); 85 plans judged by campus.validate_plan",
   "optimal_cost_my_oracle": 80,
   "by_hand": "by hand: the grader drives the first road 0->1 (energy 9), so charge 5 units (5*6 = 30) and drive (50). Optimum 80. Driving at once with battery 4 is illegal.",
   "control_without_parallel_road": {
    "team10_plan": [
     [
      "charge"
     ],
     [
      "charge"
     ],
     [
      "charge"
     ],
     [
      "charge"
     ],
     [
      "charge"
     ],
     [
      "move",
      1
     ]
    ],
    "grader_simulator": [
     true,
     80,
     "ok"
    ],
    "verdict": "OK (cost 80 = optimum)"
   },
   "symptom": "illegal plan although a legal plan exists (optimum 80)",
   "cause": "team10.py lines 158-164 and 136-147: every road returned by edges_from(u) becomes a successor priced with its OWN time/energy (improve() keeps the cheapest arrival), but the plan only records ('move', v); campus.validate_plan drives the FIRST road u -> v. With only the first road present, team10 answers correctly.",
   "suggested_fix": "When caching edges_from(building) (line 159), keep only the first road to each neighbour (dict.setdefault(road.to, road)), exactly like campus.validate_plan. No extra calls. With this change both worlds pass (out/repro_parallel_team10_fixed.txt).",
   "with_fix": "OK (cost 80 = optimum)",
   "reproduce": "py repro_parallel_team10.py team10.py   (self-contained: needs only campus.py, team10.py and this script, all in one folder; the optimum is computed there by brute force judged by campus.validate_plan)"
  }
 ],
 "runs": [
  {
   "command": "py break_it.py team10.py --oracle my_oracle.py --tries 40",
   "official": true,
   "campuses": 40,
   "seeds": "5000-5039",
   "queries": 120,
   "result": "no failure (40/40 ok, heuristic check passed on every campus)",
   "output": "out/break_team10_output.txt"
  },
  {
   "command": "py break_it.py team10.py --oracle my_oracle.py --tries 300 --start-seed 7000 --queries 5",
   "campuses": 300,
   "seeds": "7000-7299",
   "queries": 1500,
   "result": "no failure (300/300 ok, heuristic check passed on every campus)",
   "output": "out/break_team10_extra_s7000_t300_q5.txt"
  },
  {
   "command": "py break_it.py team10.py --oracle my_oracle.py --tries 300 --start-seed 9000 --queries 5",
   "campuses": 300,
   "seeds": "9000-9299",
   "queries": 1500,
   "result": "no failure (300/300 ok, heuristic check passed on every campus)",
   "output": "out/break_team10_extra_s9000_t300_q5.txt"
  },
  {
   "command": "py break_it.py team10.py --oracle my_oracle.py --tries 300 --start-seed 11000 --queries 5",
   "campuses": 300,
   "seeds": "11000-11299",
   "queries": 1500,
   "result": "no failure (300/300 ok, heuristic check passed on every campus)",
   "output": "out/break_team10_extra_s11000_t300_q5.txt"
  },
  {
   "command": "py break_it.py team10.py --oracle my_oracle.py --tries 300 --start-seed 13000 --queries 5",
   "campuses": 300,
   "seeds": "13000-13299",
   "queries": 1500,
   "result": "no failure (300/300 ok, heuristic check passed on every campus)",
   "output": "out/break_team10_extra_s13000_t300_q5.txt"
  },
  {
   "command": "py stress.py team10.py --campuses 150 --start-seed 20000",
   "campuses": 150,
   "seeds": "20000-20149 (break_it parameter ranges)",
   "what": "heuristic on EVERY state (building, battery) vs exact cost from a backward Dijkstra; 15 random queries per campus (any distance, battery 0..cap) vs my_oracle",
   "result": "SUMMARY: 150 campuses, 683230 heuristic states checked, 2250 solve queries, worst solve time 0.01s, max calls/budget 0.083, problems 0",
   "output": "out/stress_team10_s20000.txt"
  },
  {
   "command": "py stress.py team10.py --campuses 150 --start-seed 30000 --extreme",
   "campuses": 150,
   "seeds": "30000-30149",
   "changes": [
    "n=20..200",
    "cap=6..300",
    "charger_frac=0..1",
    "one_way_frac up to 0.6",
    "wait_frac up to 1.0",
    "speed=0.5..7.5",
    "charge_time=0..200"
   ],
   "result": "SUMMARY: 150 campuses, 981940 heuristic states checked, 2250 solve queries, worst solve time 0.11s, max calls/budget 0.087, problems 0",
   "output": "out/stress_team10_s30000_extreme.txt"
  },
  {
   "command": "py probe_team10_changes.py team10.py",
   "campuses": 12,
   "seeds": "7000-7011 (hidden size, n=110)",
   "queries": 144,
   "changes": [
    "charge_time=2.5",
    "charge_time=20",
    "6 random other chargers",
    "capacity=20"
   ],
   "result": "SUMMARY: 144 queries, 144 legal and optimal, 2880 heuristic states checked, max 105 calls (budget 1200), worst 0.01s, problems 0",
   "output": "out/probe_team10_changes.txt"
  },
  {
   "command": "py repro_parallel_team10.py team10.py",
   "campuses": "2 hand-made worlds (self-contained script; optimum by brute force over all plans, judged by campus.validate_plan)",
   "queries": 2,
   "result": "FAIL on both worlds: A cost 475 vs optimum 200 (contract missed); B illegal plan (action 0: battery 4 is not enough for 9), a legal plan of cost 80 exists",
   "output": "out/repro_parallel_team10_standalone.txt"
  },
  {
   "command": "py repro_parallel_team10.py team10_fixed.py",
   "what": "the same two worlds with the suggested one-line fix applied to a copy of team10.py",
   "result": "OK (cost 200 = optimum); OK (cost 80 = optimum)",
   "output": "out/repro_parallel_team10_fixed.txt"
  },
  {
   "command": "py break_it.py team10_fixed.py --oracle my_oracle.py --tries 40",
   "campuses": 40,
   "seeds": "5000-5039",
   "queries": 120,
   "result": "no failure (40/40 ok, heuristic check passed on every campus)",
   "output": "out/break_team10_fixed_output.txt",
   "what": "regression check of the suggested fix on generated campuses"
  }
 ],
 "parallel_roads_in_generated_campuses": {
  "campuses": 1240,
  "parallel_roads": 0
 }
}