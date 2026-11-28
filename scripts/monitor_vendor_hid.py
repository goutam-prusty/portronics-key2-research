"""
monitor_vendor_hid.py
Monitors the vendor-defined HID collections (col02: 0xFF01, col05: 0xFFBC)
and Consumer Control collection (col03: 0x000C) using non-blocking overlapped ReadFile
to observe receiver behavior when keyboard is power-cycled.
"""

import ctypes
from ctypes import wintypes
import time
import json
from pathlib import Path

kernel32 = ctypes.windll.kernel32

GENERIC_READ = 0x80000000
FILE_SHARE_READ = 1
FILE_SHARE_WRITE = 2
OPEN_EXISTING = 3
FILE_FLAG_OVERLAPPED = 0x40000000

class OVERLAPPED(ctypes.Structure):
    _fields_ = [
        ("Internal", wintypes.ULONG),
        ("InternalHigh", wintypes.ULONG),
        ("Offset", wintypes.DWORD),
        ("OffsetHigh", wintypes.DWORD),
        ("hEvent", wintypes.HANDLE)
    ]

def monitor_collections(timeout_seconds=5):
    with open("captures/usb/hid_capabilities_extracted.json", "r", encoding="utf-8") as f:
        colls = json.load(f)
    
    watched_handles = {}
    for c in colls:
        page = c["Caps"]["UsagePage"]
        usage = c["Caps"]["Usage"]
        path = c["DevicePath"]
        in_len = c["Caps"]["InputReportByteLength"]
        
        # We watch col02 (0xFF01), col03 (0x000C), col04 (0x0001/0x0080), col05 (0xFFBC)
        if page in ("0xff01", "0x000c", "0x0001", "0xffbc") and in_len > 0 and "mi_00" not in path:
            h = kernel32.CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, None, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, None)
            if h != ctypes.c_void_p(-1).value and h != 0:
                hEvent = kernel32.CreateEventW(None, True, False, None)
                ov = OVERLAPPED()
                ov.hEvent = hEvent
                buf = ctypes.create_string_buffer(in_len)
                watched_handles[path] = {
                    "hDevice": h,
                    "hEvent": hEvent,
                    "ov": ov,
                    "buf": buf,
                    "in_len": in_len,
                    "name": f"Page {page} Usage {usage} (Len={in_len})"
                }
                # Issue initial non-blocking read
                read_bytes = wintypes.DWORD(0)
                kernel32.ReadFile(h, buf, in_len, ctypes.byref(read_bytes), ctypes.byref(ov))
                print(f"[+] Watching {watched_handles[path]['name']}")

    if not watched_handles:
        print("[-] No readable vendor collections opened.")
        return

    print(f"[*] Monitoring for {timeout_seconds} seconds...")
    start = time.time()
    events = []
    
    while time.time() - start < timeout_seconds:
        for path, item in watched_handles.items():
            # Check event
            res = kernel32.WaitForSingleObject(item["hEvent"], 0)
            if res == 0: # Signaled
                transferred = wintypes.DWORD(0)
                if kernel32.GetOverlappedResult(item["hDevice"], ctypes.byref(item["ov"]), ctypes.byref(transferred), False):
                    data = list(item["buf"][:transferred.value])
                    evt = {
                        "Time": time.time(),
                        "Target": item["name"],
                        "Bytes": [f"0x{b:02x}" for b in data]
                    }
                    print(f"[!] RECEIVED on {item['name']}: {evt['Bytes']}")
                    events.append(evt)
                # Reset event and re-issue read
                kernel32.ResetEvent(item["hEvent"])
                read_bytes = wintypes.DWORD(0)
                kernel32.ReadFile(item["hDevice"], item["buf"], item["in_len"], ctypes.byref(read_bytes), ctypes.byref(item["ov"]))
        time.sleep(0.02)

    for path, item in watched_handles.items():
        kernel32.CancelIo(item["hDevice"])
        kernel32.CloseHandle(item["hDevice"])
        kernel32.CloseHandle(item["hEvent"])

    print(f"[*] Monitoring ended. Total events captured: {len(events)}")
    out_file = Path("captures/usb/vendor_monitor_events.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(events, f, indent=2)
    print(f"[+] Events written to {out_file}")

if __name__ == "__main__":
    monitor_collections(3)
