"""Waits for mains power, and keeps the computer awake while the calling program runs."""
import ctypes, os, time
class S(ctypes.Structure):
    _fields_=[("ac",ctypes.c_ubyte),("flag",ctypes.c_ubyte),("pct",ctypes.c_ubyte),("saver",ctypes.c_ubyte),("a",ctypes.c_ulong),("b",ctypes.c_ulong)]
def plugged():
    s=S(); ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(s)); return s.ac==1
def awake(): ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
def wait_for_power():
    said=False
    while not plugged():
        if not said: print("ON BATTERY: waiting for the charger", time.strftime("%d.%m %H:%M"), flush=True); said=True
        time.sleep(10)
    if said: print("PLUGGED IN", time.strftime("%d.%m %H:%M"), flush=True); time.sleep(30)
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[k]="1"
