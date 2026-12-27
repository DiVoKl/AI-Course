{
 "team_file": "team09_b.py",
 "router_file": "team09.py",
 "size": "public",
 "contract": {
  "improve": 0.9
 },
 "days": [
  {
   "seed": 7337,
   "size": "public",
   "mode": "dynamic",
   "params": {
    "robots": 2,
    "orders": 18,
    "tightness": 1.0,
    "downs": 1,
    "campus": {
     "cap": 40,
     "charger_frac": 0.05,
     "one_way_frac": 0.3
    }
   },
   "runs": [
    {
     "status": "ok",
     "error": null,
     "official_cost": 28280.35,
     "check_ok": true,
     "violations": [],
     "schedule_secs": 2.02,
     "schedule_error": null,
     "schedule_over": false,
     "late": [
      3,
      4,
      5,
      7,
      8,
      9,
      10,
      11,
      12,
      13,
      14,
      16
     ],
     "missed": [
      15
     ],
     "stranded": [],
     "queue_wait": 640.0,
     "replans": [
      {
       "time": 20,
       "kind": "new_orders",
       "secs": 0.884,
       "error": null,
       "over": false
      },
      {
       "time": 140,
       "kind": "new_orders",
       "secs": 1.398,
       "error": null,
       "over": false
      },
      {
       "time": 2500,
       "kind": "robot_down",
       "secs": 0.48,
       "error": null,
       "over": false
      },
      {
       "time": 3010,
       "kind": "new_orders",
       "secs": 0.524,
       "error": null,
       "over": false
      },
      {
       "time": 4620,
       "kind": "new_orders",
       "secs": 0.479,
       "error": null,
       "over": false
      },
      {
       "time": 7100,
       "kind": "new_orders",
       "secs": 0.356,
       "error": null,
       "over": false
      },
      {
       "time": 7130,
       "kind": "new_orders",
       "secs": 0.489,
       "error": null,
       "over": false
      },
      {
       "time": 8160,
       "kind": "new_orders",
       "secs": 0.279,
       "error": null,
       "over": false
      },
      {
       "time": 8390,
       "kind": "new_orders",
       "secs": 0.576,
       "error": null,
       "over": false
      }
     ],
     "router": {
      "requests": 23359,
      "cache_hits": 22698,
      "solver_runs": 643,
      "edge_calls": 38580,
      "no_route": 248,
      "errors": 0,
      "solver_secs": 0.7502892490004456,
      "max_calls": 60
     },
     "router_failures": [],
     "what_ifs": 111,
     "warnings": [],
     "valid": true
    }
   ],
   "cost": 28280.35,
   "replay": "replay_team09_b_public_7337_custom.html"
  }
 ],
 "contract_check": null
}