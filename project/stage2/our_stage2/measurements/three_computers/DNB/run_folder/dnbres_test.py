"""How many runs at a time? Days 8031-8050: hidden-size static + dynamic, and public static days as a pure speed check (their search ends by step count)."""
import ctypes, os, subprocess, sys, threading, time
import power
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,"DNBRES_test")
class M(ctypes.Structure):
    _fields_=[("len",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in("tp","ap","tpf","apf","tv","av","ave")]
def free():
    m=M(); m.len=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap/2**30
def bench(tag,jobs,size,mode):
    power.wait_for_power(); low=[free()]; stop=threading.Event(); ac=[True]
    def look():
        while not stop.wait(2): low[0]=min(low[0],free()); ac[0]=ac[0] and power.plugged()
    t=threading.Thread(target=look); t.start(); t0=time.time()
    p=subprocess.run([sys.executable,"bench.py","run","../our_stage2/team09_b.py","--tag",tag,"--size",size,"--mode",mode,"--seeds","8031","8050","--jobs",str(jobs)],cwd=D,stdout=subprocess.DEVNULL)
    stop.set(); t.join(); print("%s %s %s jobs %d: %.0f s, lowest free RAM %.1f GB, plugged in all the time: %s, exit %d"%(time.strftime("%H:%M:%S"),tag,size,jobs,time.time()-t0,low[0],ac[0],p.returncode),flush=True)
power.awake()
for tag,j in(("DNB_w1",1),("DNB_w4",4),("DNB_w7",7),("DNB_w13",13),("DNB_w20",20)):
    bench(tag,j,"public","static"); bench(tag,j,"hidden","both"); time.sleep(60)
print("TEST DONE",flush=True)
