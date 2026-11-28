"""
inspect_usb_receiver.py
Extracts USB and HID device tree information using pure Python standard library (ctypes/subprocess).
Does not require pyusb, libusb, or any external pip packages.
"""

import sys
import json
import subprocess
from pathlib import Path

def run_powershell_query(vid: str = "25A7", pid: str = "FA67") -> dict:
    ps_command = f"""
    Get-CimInstance Win32_PnPEntity | 
        Where-Object {{ $_.DeviceID -like "*VID_{vid}&PID_{pid}*" }} | 
        Select-Object Name, DeviceID, Manufacturer, PNPClass, Service, Status | 
        ConvertTo-Json -Compress
    """
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_command],
        capture_output=True,
        text=True
    )
    if proc.returncode != 0:
        return {"error": proc.stderr.strip()}
    
    try:
        data = json.loads(proc.stdout.strip())
        return {"devices": data if isinstance(data, list) else [data]}
    except json.JSONDecodeError:
        return {"raw_output": proc.stdout.strip()}

def main():
    vid = "25A7"
    pid = "FA67"
    print(f"[*] Querying Windows PnP Subsystem for VID: 0x{vid}, PID: 0x{pid}...")
    result = run_powershell_query(vid, pid)
    
    out_dir = Path(__file__).resolve().parent.parent / "captures" / "usb"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "receiver_summary.json"
    
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    
    print(f"[+] Successfully wrote USB receiver summary to: {out_file}")
    if "devices" in result:
        for idx, dev in enumerate(result["devices"]):
            print(f"  [{idx+1}] {dev.get('Name')} | Class: {dev.get('PNPClass')} | ID: {dev.get('DeviceID')}")

if __name__ == "__main__":
    main()
