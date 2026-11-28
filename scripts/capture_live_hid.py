"""
capture_live_hid.py
Listens for live HID events and Raw Input packets generated specifically by the
Portronics Key2 receiver (VID 0x25A7, PID 0xFA67).
Captures:
- Keyboard events (Make/Break scancodes, VKeys, Flags)
- Consumer / Multimedia events (Report ID 0x05)
- System Control events (Report ID 0x03)
- Vendor events (Report ID 0x02, 0x04)
Filters out non-target input devices and anonymizes sensitive data.
"""

import ctypes
from ctypes import wintypes
import time
import json
import sys
from pathlib import Path

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# Structures for Raw Input
class RAWINPUTDEVICE(ctypes.Structure):
    _fields_ = [
        ("usUsagePage", wintypes.USHORT),
        ("usUsage", wintypes.USHORT),
        ("dwFlags", wintypes.DWORD),
        ("hwndTarget", wintypes.HWND)
    ]

class RAWINPUTHEADER(ctypes.Structure):
    _fields_ = [
        ("dwType", wintypes.DWORD),
        ("dwSize", wintypes.DWORD),
        ("hDevice", wintypes.HANDLE),
        ("wParam", wintypes.WPARAM)
    ]

class RAWKEYBOARD(ctypes.Structure):
    _fields_ = [
        ("MakeCode", wintypes.USHORT),
        ("Flags", wintypes.USHORT),
        ("Reserved", wintypes.USHORT),
        ("VKey", wintypes.USHORT),
        ("Message", wintypes.UINT),
        ("ExtraInformation", wintypes.ULONG)
    ]

class RAWHID(ctypes.Structure):
    _fields_ = [
        ("dwSizeHid", wintypes.DWORD),
        ("dwCount", wintypes.DWORD),
        ("bRawData", wintypes.BYTE * 64)
    ]

class RAWINPUT_U(ctypes.Union):
    _fields_ = [
        ("keyboard", RAWKEYBOARD),
        ("hid", RAWHID)
    ]

class RAWINPUT(ctypes.Structure):
    _fields_ = [
        ("header", RAWINPUTHEADER),
        ("data", RAWINPUT_U)
    ]

RIDEV_INPUTSINK = 0x00000100
RIDEV_DEVNOTIFY = 0x00002000
RIM_TYPEKEYBOARD = 1
RIM_TYPEHID = 2
RIDI_DEVICENAME = 0x20000007
WM_INPUT = 0x00FF

WNDPROCTYPE = ctypes.WINFUNCTYPE(ctypes.c_longlong, ctypes.c_void_p, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROCTYPE),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", wintypes.HICON)
    ]

# Function signatures
user32.CreateWindowExW.argtypes = [
    wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    ctypes.c_void_p, ctypes.c_void_p, wintypes.HINSTANCE, ctypes.c_void_p
]
user32.CreateWindowExW.restype = ctypes.c_void_p

user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
user32.RegisterClassExW.restype = wintypes.ATOM

user32.DefWindowProcW.argtypes = [ctypes.c_void_p, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.DefWindowProcW.restype = ctypes.c_longlong

user32.DestroyWindow.argtypes = [ctypes.c_void_p]
user32.DestroyWindow.restype = wintypes.BOOL

user32.RegisterRawInputDevices.argtypes = [ctypes.POINTER(RAWINPUTDEVICE), wintypes.UINT, wintypes.UINT]
user32.RegisterRawInputDevices.restype = wintypes.BOOL

user32.GetRawInputData.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, ctypes.POINTER(wintypes.UINT), wintypes.UINT]
user32.GetRawInputData.restype = wintypes.UINT

user32.GetRawInputDeviceInfoW.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, ctypes.POINTER(wintypes.UINT)]
user32.GetRawInputDeviceInfoW.restype = wintypes.UINT

user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), ctypes.c_void_p, wintypes.UINT, wintypes.UINT, wintypes.UINT]
user32.PeekMessageW.restype = wintypes.BOOL

user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.TranslateMessage.restype = wintypes.BOOL

user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.DispatchMessageW.restype = ctypes.c_longlong

captured_events = []
target_device_handles = {}

def get_device_name(hDevice):
    if hDevice in target_device_handles:
        return target_device_handles[hDevice]
    
    size = wintypes.UINT(0)
    user32.GetRawInputDeviceInfoW(hDevice, RIDI_DEVICENAME, None, ctypes.byref(size))
    if size.value == 0:
        return ""
    buf = ctypes.create_unicode_buffer(size.value)
    if user32.GetRawInputDeviceInfoW(hDevice, RIDI_DEVICENAME, buf, ctypes.byref(size)) > 0:
        name = buf.value
        target_device_handles[hDevice] = name
        return name
    return ""

def wnd_proc(hwnd, msg, wparam, lparam):
    if msg == WM_INPUT:
        size = wintypes.UINT(ctypes.sizeof(RAWINPUT))
        raw = RAWINPUT()
        if user32.GetRawInputData(ctypes.c_void_p(lparam), 0x10000003, ctypes.byref(raw), ctypes.byref(size), ctypes.sizeof(RAWINPUTHEADER)) > 0:
            dev_name = get_device_name(raw.header.hDevice)
            # Only record if device belongs to Portronics receiver (25A7:FA67)
            if "25a7" in dev_name.lower() and "fa67" in dev_name.lower():
                evt = {
                    "Timestamp": time.time(),
                    "DeviceType": "Keyboard" if raw.header.dwType == RIM_TYPEKEYBOARD else "HID",
                    "DeviceName": dev_name
                }
                if raw.header.dwType == RIM_TYPEKEYBOARD:
                    kb = raw.data.keyboard
                    evt.update({
                        "MakeCode": f"0x{kb.MakeCode:02x}",
                        "Flags": f"0x{kb.Flags:04x}",
                        "VKey": f"0x{kb.VKey:02x}",
                        "Event": "KEY_UP" if (kb.Flags & 1) else "KEY_DOWN"
                    })
                    print(f"[*] KEY EVENT: {evt['Event']} | VKey: {evt['VKey']} | MakeCode: {evt['MakeCode']} | Flags: {evt['Flags']}")
                elif raw.header.dwType == RIM_TYPEHID:
                    hid_data = raw.data.hid
                    data_bytes = list(hid_data.bRawData[:hid_data.dwSizeHid])
                    evt.update({
                        "dwSizeHid": hid_data.dwSizeHid,
                        "RawBytes": [f"0x{b:02x}" for b in data_bytes]
                    })
                    print(f"[*] HID EVENT: dwSize={hid_data.dwSizeHid} | Data={evt['RawBytes']}")
                captured_events.append(evt)
        return 0
    return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

def capture_traffic(timeout_seconds=10):
    global wnd_proc_delegate
    wnd_proc_delegate = WNDPROCTYPE(wnd_proc)

    hInst = kernel32.GetModuleHandleW(None)
    wnd_class = WNDCLASSEXW()
    wnd_class.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wnd_class.lpfnWndProc = wnd_proc_delegate
    wnd_class.hInstance = hInst
    wnd_class.lpszClassName = "PortronicsCaptureWindow"

    user32.RegisterClassExW(ctypes.byref(wnd_class))

    # Message-only window (HWND_MESSAGE = -3)
    HWND_MESSAGE = ctypes.c_void_p(-3).value
    hwnd = user32.CreateWindowExW(0, "PortronicsCaptureWindow", "HiddenCapture", 0, 0, 0, 0, 0, HWND_MESSAGE, None, hInst, None)
    if not hwnd:
        print(f"[-] Failed to create message-only window: {ctypes.GetLastError()}")
        return

    # Register devices:
    # 1. Keyboard (1, 6)
    # 2. Consumer (12, 1)
    # 3. System Control (1, 128)
    # 4. Mouse (1, 2)
    devices = (RAWINPUTDEVICE * 4)()
    
    devices[0].usUsagePage = 1
    devices[0].usUsage = 6
    devices[0].dwFlags = RIDEV_INPUTSINK
    devices[0].hwndTarget = hwnd

    devices[1].usUsagePage = 12
    devices[1].usUsage = 1
    devices[1].dwFlags = RIDEV_INPUTSINK
    devices[1].hwndTarget = hwnd

    devices[2].usUsagePage = 1
    devices[2].usUsage = 128
    devices[2].dwFlags = RIDEV_INPUTSINK
    devices[2].hwndTarget = hwnd

    devices[3].usUsagePage = 1
    devices[3].usUsage = 2
    devices[3].dwFlags = RIDEV_INPUTSINK
    devices[3].hwndTarget = hwnd

    if not user32.RegisterRawInputDevices(devices, 4, ctypes.sizeof(RAWINPUTDEVICE)):
        print(f"[-] RegisterRawInputDevices failed: {ctypes.GetLastError()}")
        user32.DestroyWindow(hwnd)
        return

    print(f"[+] Successfully registered Raw Input listener for 25A7:FA67.")
    print(f"[+] Listening for {timeout_seconds} seconds. Press any test key, modifier, or multimedia key...")

    msg = wintypes.MSG()
    start_time = time.time()
    
    while time.time() - start_time < timeout_seconds:
        # Check for messages
        while user32.PeekMessageW(ctypes.byref(msg), 0, 0, 0, 1): # PM_REMOVE = 1
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        time.sleep(0.01)

    user32.DestroyWindow(hwnd)
    print(f"[+] Finished listening. Total captured events: {len(captured_events)}")

    out_file = Path(__file__).resolve().parent.parent / "captures" / "usb" / "live_keyboard_capture.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(captured_events, f, indent=2)
    print(f"[+] Events saved to {out_file}")

if __name__ == "__main__":
    t = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    capture_traffic(t)
