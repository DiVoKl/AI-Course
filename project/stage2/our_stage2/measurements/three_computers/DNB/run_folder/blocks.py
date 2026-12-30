"""Runs the collection in blocks of 100 days = 200 runs (static + dynamic), two at a time, then rests 5 minutes.
Blocks that are already in the database are skipped without a rest. Can be stopped at any time; start again = continue.
  python blocks.py TAG "NOTES" [--dry]"""
import datetime, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); BENCH = os.path.join(HERE, "bench"); REST = 300
tag, notes, dry = sys.argv[1], sys.argv[2], "--dry" in sys.argv
blocks = [(8031, 8100)] + [(a, a + 99) for a in range(8101, 8500, 100)] + [(a, a + 99) for a in range(7000, 7900, 100)] + [(7900, 8000)]
if dry: print(len(blocks), "blocks", sum(2 * (b - a + 1) for a, b in blocks), "runs", blocks); sys.exit()
for i, (a, b) in enumerate(blocks, 1):
    print("BLOCK %d/%d days %d-%d %s" % (i, len(blocks), a, b, datetime.datetime.now().strftime("%d.%m %H:%M")), flush=True)
    p = subprocess.Popen([sys.executable, "bench.py", "run", "../our_stage2/team09_b.py", "--tag", tag, "--size", "hidden", "--mode", "both",
                          "--seeds", str(a), str(b), "--jobs", "2", "--notes", notes], cwd=BENCH, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    todo = 0
    for line in p.stdout:
        print(line, end="", flush=True)
        m = re.search(r"(\d+) day-runs to do", line); todo = int(m.group(1)) if m else todo
    if p.wait(): sys.exit("bench.py stopped with exit code %d" % p.returncode)
    if todo and i < len(blocks): print("REST 5 minutes", flush=True); time.sleep(REST)
print("FINISHED", datetime.datetime.now(), flush=True)
