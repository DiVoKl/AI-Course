"""Calibration driver: runs bench.py on seeds 7000-7019 with different --jobs, logs elapsed time and lowest free RAM."""
import ctypes, os, subprocess, sys, threading, time
BENCH, TEAM, LOGDIR = sys.argv[1], sys.argv[2], sys.argv[3]
class M(ctypes.Structure):
    _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                ("total", "avail", "a", "b", "c", "d", "e")]
def free_gb():
    m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
for item in sys.argv[4:]:
    tag, jobs = item.split("="); low = [free_gb()]; before = low[0]; stop = threading.Event()
    def watch():
        while not stop.wait(1): low[0] = min(low[0], free_gb())
    th = threading.Thread(target=watch); th.start(); t = time.time()
    with open(os.path.join(LOGDIR, tag + ".log"), "a") as f:
        rc = subprocess.run([sys.executable, BENCH, "run", TEAM, "--tag", tag, "--seeds", "7000", "7019", "--repeat", "1",
                             "--jobs", jobs, "--notes", "IPC calibration, %s workers" % jobs], env=env, stdout=f, stderr=f).returncode
    el = time.time() - t; stop.set(); th.join()
    print("%s jobs=%s rc=%d elapsed=%.1f free_before=%.1fGB free_min=%.1fGB" % (tag, jobs, rc, el, before, low[0]), flush=True)
