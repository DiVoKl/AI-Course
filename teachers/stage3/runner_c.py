"""
runner_c.py - runs YOUR code in a separate process.  Do NOT edit.

Why: on a real day the dispatcher does not know the future. So your code runs in its own process and gets
only what a real dispatcher has: the map, the orders known so far, what already happened, and its own model.
The real delays (the day's table), the day number and the orders that did not arrive yet stay in the
simulator's process.

The simulator talks to your process with messages: train, predict, monitor, schedule, replan, route, ...
"""
import importlib.util, os, random, sys, time, traceback, types
import campus, fleet, engine

TRAIN_LIMIT = 60.0       # CPU seconds for train()
SCHEDULE_LIMIT = 30.0
REPLAN_LIMIT = 5.0


def _load(path, name):
    folder = os.path.dirname(os.path.abspath(path))
    if folder not in sys.path:
        sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _tb():
    return "\n".join(traceback.format_exc().strip().splitlines()[-6:])


# ------------------------------------------------------------------ the team process
def team_server(team_path, router_path, conn):
    # Your code sees only your own folder: the grader's folder is taken off the import path, and the grader's
    # private modules cannot be imported from here.
    mine = os.path.dirname(os.path.abspath(team_path))
    here = os.path.dirname(os.path.abspath(__file__))
    if here != mine:
        sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != here]
    for name in ("secret_world", "grader_c_full", "runday_c", "make_data_c", "ref_c", "router_ref"):
        sys.modules[name] = None
    try:
        rmod = _load(router_path, "part_a_router")
        team = _load(team_path, "team_solution")
    except Exception:  # noqa
        conn.send(("error", _tb()))
        return
    conn.send(("ready", None))
    model, ctx, day, feats = None, None, None, {}
    use_model = False
    while True:
        try:
            msg = conn.recv()
        except EOFError:
            return
        kind = msg[0]
        try:
            if kind == "quit":
                return
            elif kind == "train":
                t0 = time.process_time()
                model = team.train(msg[1])
                conn.send(("ok", round(time.process_time() - t0, 2)))
            elif kind == "predict":
                conn.send(("ok", [float(team.predict_proba(model, row)) for row in msg[1]]))
            elif kind == "monitor":
                conn.send(("ok", team.monitor(model, msg[1])))
            elif kind == "threshold":
                conn.send(("ok", float(team.THRESHOLD)))
            elif kind == "split_by_day":
                conn.send(("ok", team.split_by_day(msg[1], msg[2])))
            elif kind == "choose_threshold":
                conn.send(("ok", float(team.choose_threshold(msg[1], msg[2], msg[3]))))
            elif kind == "start_day":
                info = msg[1]
                use_model = info["use_model"]
                p = dict(fleet.SIZES[info["size"]]["campus"])
                d = campus.generate_data(info["seed"], **p)
                day = fleet.Day(info["seed"], info["size"], "dynamic", d, info["robots"], list(info["orders"]), [],
                                info["day_len"], info["router_budget"], {})
                dref = [d]
                R = engine.Router(dref, rmod.solve, info["router_budget"])
                ctx = engine.Context(day, R, random.Random(info["rng_seed"]), engine.Log(), dref)
                ctx.day.rain = info["rain"]
                feats = dict(info["features"])
                ctx.features = lambda oid: feats.get(oid)
                ctx.risk = (lambda oid: float(team.predict_proba(model, feats[oid])) if oid in feats else None) \
                    if use_model else (lambda oid: None)
                conn.send(("ok", None))
            elif kind == "schedule":
                ctx._deadline = time.process_time() + SCHEDULE_LIMIT
                t0 = time.process_time()
                plan = team.schedule(ctx.day, ctx)
                conn.send(("ok", (plan, round(time.process_time() - t0, 2))))
            elif kind == "replan":
                state, event, new_orders, new_feats = msg[1], msg[2], msg[3], msg[4]
                day.orders.extend(new_orders)
                feats.update(new_feats)
                ctx._deadline = time.process_time() + REPLAN_LIMIT
                t0 = time.process_time()
                plan = team.replan(state, event, ctx)
                conn.send(("ok", (plan, round(time.process_time() - t0, 3))))
            elif kind == "route":
                conn.send(("ok", ctx.router.route(msg[1], msg[2], msg[3])))
            elif kind == "end_day":
                conn.send(("ok", {"router": dict(ctx.router.stats), "router_failures": ctx.router.failures[:20],
                                  "series": ctx.log.series, "notes": ctx.log.notes, "what_ifs": ctx.what_ifs}))
            else:
                conn.send(("error", "unknown message %r" % (kind,)))
        except Exception:  # noqa
            conn.send(("error", _tb()))


# ------------------------------------------------------------------ the simulator side
DATA_DIRS = ("history", "realdays", "monitor")
SKIP = ("__pycache__", "replay_*", "results_*", "hidden_results_*", ".git", ".venv", "venv", "*.zip") + DATA_DIRS


def sandbox(team_path, router_path, official_dir=None, official_files=()):
    """A fresh copy of the team's folder WITHOUT the data folders (history, realdays, monitor).
    Your code gets its data only from the grader (train(rows), predict_proba(model, row), ...) - the same here
    as in the hidden grading. Returns (team copy, router copy, folder to delete afterwards)."""
    import shutil, tempfile
    src = os.path.dirname(os.path.abspath(team_path))
    tmp = tempfile.mkdtemp(prefix="partc_")
    dst = os.path.join(tmp, "team")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP))
    for f in official_files:                                  # the official files, whatever the team has
        shutil.copy(os.path.join(official_dir, f), dst)
    return (os.path.join(dst, os.path.basename(team_path)), os.path.join(dst, os.path.basename(router_path)), tmp)


class TeamProcess:
    """Starts the team process and talks to it."""

    def __init__(self, team_path, router_path, cwd=None, env=None):
        import multiprocessing as mp
        self.mp = mp
        self.conn, child = mp.Pipe()
        old = os.getcwd()
        if cwd:
            os.chdir(cwd)
        try:
            self.proc = mp.Process(target=team_server, args=(team_path, router_path, child), daemon=True)
            self.proc.start()
        finally:
            os.chdir(old)
        st, info = self._recv(60)
        if st != "ready":
            raise RuntimeError("your files could not be loaded:\n" + str(info))

    def _recv(self, timeout):
        if not self.conn.poll(timeout):
            self.kill()
            raise TimeoutError("your code did not answer within %d s" % timeout)
        return self.conn.recv()

    def call(self, timeout, *msg):
        self.conn.send(msg)
        st, val = self._recv(timeout)
        if st != "ok":
            raise RuntimeError(val)
        return val

    def kill(self):
        if self.proc.is_alive():
            self.proc.terminate()

    def close(self):
        try:
            self.conn.send(("quit",))
        except Exception:  # noqa
            pass
        self.proc.join(2)
        self.kill()


class RouterProxy:
    """Looks like engine.Router to the simulator, but asks the team process (where the team's router runs)."""

    def __init__(self, tp):
        self.tp, self._cache = tp, {}
        self.stats = {}
        self.failures = []

    def route(self, a, b, battery):
        key = (a, b, int(battery))
        if key not in self._cache:
            self._cache[key] = self.tp.call(120, "route", a, b, int(battery))
        return self._cache[key]

    def clear_cache(self):
        self._cache.clear()


def run_real_day(tp, seed, size, day_no, real, use_model, rng_seed=0, record=False, threshold=None):
    """One real day: the team process plans, the simulator executes with the real delays.
    Returns a dict like part B's worker output, plus the risk the team's model gave each order."""
    import features_c, validate_b, world_c
    day = fleet.make_day(seed, size, "dynamic", world_c.DAY_PARAMS, day=day_no)
    M = features_c.MapTimes(day.data)
    rain = real.rain if real is not None else 0
    known0 = [o for o in day.orders if o.known_at == 0]
    feats = features_c.compute(known0, known0, 0, day.data, M, rain, [(r.start, 0) for r in day.robots])
    tp.call(60, "start_day", {"seed": seed, "size": size, "robots": day.robots, "orders": known0,
                              "day_len": day.day_len, "router_budget": day.router_budget, "rng_seed": rng_seed,
                              "rain": rain, "features": feats, "use_model": use_model})
    out = {"status": "ok", "schedule_error": None, "schedule_over": False}
    try:
        plan, secs = tp.call(SCHEDULE_LIMIT * 3 + 60, "schedule")
    except Exception as ex:  # noqa
        plan, secs, out["schedule_error"] = {}, None, str(ex)
    out["schedule_secs"] = secs
    out["schedule_over"] = secs is not None and secs > SCHEDULE_LIMIT
    if out["schedule_over"]:
        plan = {}
    replans = []

    def rp(state, ev):
        new_orders, new_feats = [], {}
        if ev["kind"] == "new_orders":
            rf = [(r.free_building, r.free_at) for r in state.robots
                  if not r.stranded and r.free_at is not None and r.down_until is None]
            pend = [state.orders[oid] for oid in state.pending]
            new_orders = [state.orders[oid] for oid in ev["orders"]]
            new_feats = features_c.compute(new_orders, pend, state.time, day.data, M, rain, rf)
            feats.update(new_feats)
        try:
            new, secs2 = tp.call(REPLAN_LIMIT * 3 + 30, "replan", state, ev, new_orders, new_feats)
            err = None
        except Exception as ex:  # noqa
            new, secs2, err = None, None, str(ex)[-400:]
        over = secs2 is not None and secs2 > REPLAN_LIMIT
        replans.append({"time": ev["time"], "kind": ev["kind"], "secs": secs2 if secs2 is not None else -1,
                        "error": err, "over": over})
        return None if (over or err) else new

    starts = [(r.id, r.start, r.battery, 0, 0) for r in day.robots]
    sim = engine.Sim(day, RouterProxy(tp), plan, starts, events=day.events, replan=rp, record=record,
                     alpha=day.alpha, service=day.service_time, missed_penalty=day.missed_penalty, real=real)
    res = sim.run()
    stats = tp.call(60, "end_day")
    logs = {r.id: r.log for r in sim.robots.values()}
    chk = validate_b.check(day, logs, real=real)
    risk = {}
    if use_model:
        ids = sorted(feats)
        probs = tp.call(120, "predict", [feats[i] for i in ids])
        risk = dict(zip(ids, probs))
    out.update({"cost": chk["cost"], "check_ok": chk["ok"], "violations": chk["violations"],
                "late": chk["late"], "missed": chk["missed"], "stranded": res.stranded, "queue_wait": res.queue_wait,
                "delivered": res.delivered, "warnings": res.warnings, "replans": replans, "logs": logs,
                "segs": {r.id: r.segs for r in sim.robots.values()}, "risk": risk, "features": feats,
                "threshold": threshold, "rain": rain, "day": day})
    out.update(stats)
    return out
