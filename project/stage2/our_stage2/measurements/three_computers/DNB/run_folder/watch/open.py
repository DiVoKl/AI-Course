"""Explains every flagged day that is not in causes.json yet."""
import sqlite3,json,subprocess,sys
known={(d["seed"],d["mode"]) for d in json.load(open("watch/causes.json",encoding="utf-8"))["days"]}
for s,m,f in sqlite3.connect("file:watch/watch.db?mode=ro",uri=True).execute("select seed,mode,flag from cmp where flag not in('','skipped')"):
    if (s,m.split("@")[0]) not in known: print("=====",s,m,f); p=subprocess.run([sys.executable,"watch/explain.py",str(s),m.split("@")[0]],capture_output=True,text=True); print(p.stdout,p.stderr[-500:])
