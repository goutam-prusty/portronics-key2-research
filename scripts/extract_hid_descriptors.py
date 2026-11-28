"""
extract_hid_descriptors.py
Interrogates Windows hid.dll and SetupAPI via ctypes to extract full HID capabilities,
preparsed data, report lengths, report IDs, button/value caps, and feature reports
for all collections of the Portronics Key2 receiver (VID 0x25A7, PID 0xFA67).
"""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path

# Load system DLLs
hid = ctypes.windll.hid
setupapi = ctypes.windll.setupapi
kernel32 = ctypes.windll.kernel32

# GUID for HID class: {4D1E55B2-F16F-11CF-88CB-001111000030}
class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", wintypes.BYTE * 8)
    ]

HID_GUID = GUID(0x4D1E55B2, 0xF16F, 0x11CF, (wintypes.BYTE * 8)(0x88, 0xCB, 0x00, 0x11, 0x11, 0x00, 0x00, 0x30))

class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wintypes.DWORD),
        ("Reserved", ctypes.POINTER(wintypes.ULONG))
    ]

class HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_ = [
        ("Size", wintypes.ULONG),
        ("VendorID", wintypes.USHORT),
        ("ProductID", wintypes.USHORT),
        ("VersionNumber", wintypes.USHORT)
    ]

class HIDP_CAPS(ctypes.Structure):
    _fields_ = [
        ("Usage", wintypes.USHORT),
        ("UsagePage", wintypes.USHORT),
        ("InputReportByteLength", wintypes.USHORT),
        ("OutputReportByteLength", wintypes.USHORT),
        ("FeatureReportByteLength", wintypes.USHORT),
        ("Reserved", wintypes.USHORT * 17),
        ("NumberLinkCollectionNodes", wintypes.USHORT),
        ("NumberInputButtonCaps", wintypes.USHORT),
        ("NumberInputValueCaps", wintypes.USHORT),
        ("NumberInputDataIndices", wintypes.USHORT),
        ("NumberOutputButtonCaps", wintypes.USHORT),
        ("NumberOutputValueCaps", wintypes.USHORT),
        ("NumberOutputDataIndices", wintypes.USHORT),
        ("NumberFeatureButtonCaps", wintypes.USHORT),
        ("NumberFeatureValueCaps", wintypes.USHORT),
        ("NumberFeatureDataIndices", wintypes.USHORT),
    ]

class Range(ctypes.Structure):
    _fields_ = [
        ("UsageMin", wintypes.USHORT),
        ("UsageMax", wintypes.USHORT),
        ("StringMin", wintypes.USHORT),
        ("StringMax", wintypes.USHORT),
        ("DesignatorMin", wintypes.USHORT),
        ("DesignatorMax", wintypes.USHORT),
        ("DataIndexMin", wintypes.USHORT),
        ("DataIndexMax", wintypes.USHORT),
    ]

class NotRange(ctypes.Structure):
    _fields_ = [
        ("Usage", wintypes.USHORT),
        ("Reserved1", wintypes.USHORT),
        ("StringIndex", wintypes.USHORT),
        ("Reserved2", wintypes.USHORT),
        ("DesignatorIndex", wintypes.USHORT),
        ("Reserved3", wintypes.USHORT),
        ("DataIndex", wintypes.USHORT),
        ("Reserved4", wintypes.USHORT),
    ]

class ButtonRangeOrNot(ctypes.Union):
    _fields_ = [
        ("Range", Range),
        ("NotRange", NotRange)
    ]

class HIDP_BUTTON_CAPS(ctypes.Structure):
    _fields_ = [
        ("UsagePage", wintypes.USHORT),
        ("ReportID", wintypes.BYTE),
        ("IsAlias", wintypes.BOOLEAN),
        ("BitField", wintypes.USHORT),
        ("LinkCollection", wintypes.USHORT),
        ("LinkUsage", wintypes.USHORT),
        ("LinkUsagePage", wintypes.USHORT),
        ("IsRange", wintypes.BOOLEAN),
        ("IsStringRange", wintypes.BOOLEAN),
        ("IsDesignatorRange", wintypes.BOOLEAN),
        ("IsAbsolute", wintypes.BOOLEAN),
        ("Reserved", wintypes.ULONG * 10),
        ("u", ButtonRangeOrNot)
    ]

class ValueRangeOrNot(ctypes.Union):
    _fields_ = [
        ("Range", Range),
        ("NotRange", NotRange)
    ]

class HIDP_VALUE_CAPS(ctypes.Structure):
    _fields_ = [
        ("UsagePage", wintypes.USHORT),
        ("ReportID", wintypes.BYTE),
        ("IsAlias", wintypes.BOOLEAN),
        ("BitField", wintypes.USHORT),
        ("LinkCollection", wintypes.USHORT),
        ("LinkUsage", wintypes.USHORT),
        ("LinkUsagePage", wintypes.USHORT),
        ("IsRange", wintypes.BOOLEAN),
        ("IsStringRange", wintypes.BOOLEAN),
        ("IsDesignatorRange", wintypes.BOOLEAN),
        ("IsAbsolute", wintypes.BOOLEAN),
        ("HasNull", wintypes.BOOLEAN),
        ("Reserved", wintypes.BYTE),
        ("BitSize", wintypes.USHORT),
        ("ReportCount", wintypes.USHORT),
        ("Reserved2", wintypes.USHORT * 5),
        ("UnitsExp", wintypes.ULONG),
        ("Units", wintypes.ULONG),
        ("LogicalMin", wintypes.LONG),
        ("LogicalMax", wintypes.LONG),
        ("PhysicalMin", wintypes.LONG),
        ("PhysicalMax", wintypes.LONG),
        ("u", ValueRangeOrNot)
    ]

DIGCF_PRESENT = 0x00000002
DIGCF_DEVICEINTERFACE = 0x00000010
FILE_SHARE_READ = 0x00000001
FILE_SHARE_WRITE = 0x00000002
OPEN_EXISTING = 3
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

# System DLL function configurations with 64-bit pointers
setupapi.SetupDiGetClassDevsW.argtypes = [ctypes.POINTER(GUID), wintypes.LPCWSTR, wintypes.HWND, wintypes.DWORD]
setupapi.SetupDiGetClassDevsW.restype = ctypes.c_void_p

setupapi.SetupDiEnumDeviceInterfaces.argtypes = [ctypes.c_void_p, wintypes.LPVOID, ctypes.POINTER(GUID), wintypes.DWORD, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)]
setupapi.SetupDiEnumDeviceInterfaces.restype = wintypes.BOOL

setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [ctypes.c_void_p, ctypes.POINTER(SP_DEVICE_INTERFACE_DATA), wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
setupapi.SetupDiGetDeviceInterfaceDetailW.restype = wintypes.BOOL

setupapi.SetupDiDestroyDeviceInfoList.argtypes = [ctypes.c_void_p]
setupapi.SetupDiDestroyDeviceInfoList.restype = wintypes.BOOL

kernel32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
kernel32.CreateFileW.restype = ctypes.c_void_p

kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
kernel32.CloseHandle.restype = wintypes.BOOL

hid.HidD_GetAttributes.argtypes = [ctypes.c_void_p, ctypes.POINTER(HIDD_ATTRIBUTES)]
hid.HidD_GetAttributes.restype = wintypes.BOOLEAN

hid.HidD_GetManufacturerString.argtypes = [ctypes.c_void_p, wintypes.LPVOID, wintypes.ULONG]
hid.HidD_GetManufacturerString.restype = wintypes.BOOLEAN

hid.HidD_GetProductString.argtypes = [ctypes.c_void_p, wintypes.LPVOID, wintypes.ULONG]
hid.HidD_GetProductString.restype = wintypes.BOOLEAN

hid.HidD_GetSerialNumberString.argtypes = [ctypes.c_void_p, wintypes.LPVOID, wintypes.ULONG]
hid.HidD_GetSerialNumberString.restype = wintypes.BOOLEAN

hid.HidD_GetPreparsedData.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPVOID)]
hid.HidD_GetPreparsedData.restype = wintypes.BOOLEAN

hid.HidD_FreePreparsedData.argtypes = [wintypes.LPVOID]
hid.HidD_FreePreparsedData.restype = wintypes.BOOLEAN

hid.HidP_GetCaps.argtypes = [wintypes.LPVOID, ctypes.POINTER(HIDP_CAPS)]
hid.HidP_GetCaps.restype = wintypes.LONG

hid.HidP_GetButtonCaps.argtypes = [wintypes.USHORT, ctypes.POINTER(HIDP_BUTTON_CAPS), ctypes.POINTER(wintypes.USHORT), wintypes.LPVOID]
hid.HidP_GetButtonCaps.restype = wintypes.LONG

hid.HidP_GetValueCaps.argtypes = [wintypes.USHORT, ctypes.POINTER(HIDP_VALUE_CAPS), ctypes.POINTER(wintypes.USHORT), wintypes.LPVOID]
hid.HidP_GetValueCaps.restype = wintypes.LONG

hid.HidD_GetFeature.argtypes = [ctypes.c_void_p, wintypes.LPVOID, wintypes.ULONG]
hid.HidD_GetFeature.restype = wintypes.BOOLEAN

def enum_hid_devices(target_vid=0x25A7, target_pid=0xFA67):
    hDevInfo = setupapi.SetupDiGetClassDevsW(ctypes.byref(HID_GUID), None, None, DIGCF_PRESENT | DIGCF_DEVICEINTERFACE)
    if hDevInfo == INVALID_HANDLE_VALUE or hDevInfo is None:
        raise ctypes.WinError()

    interface_data = SP_DEVICE_INTERFACE_DATA()
    interface_data.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
    index = 0
    collections = []

    while setupapi.SetupDiEnumDeviceInterfaces(hDevInfo, None, ctypes.byref(HID_GUID), index, ctypes.byref(interface_data)):
        index += 1
        req_size = wintypes.DWORD(0)
        setupapi.SetupDiGetDeviceInterfaceDetailW(hDevInfo, ctypes.byref(interface_data), None, 0, ctypes.byref(req_size), None)
        
        detail_buffer = ctypes.create_string_buffer(req_size.value)
        cbSize = wintypes.DWORD(8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 5)
        ctypes.memmove(detail_buffer, ctypes.byref(cbSize), ctypes.sizeof(cbSize))
        
        if setupapi.SetupDiGetDeviceInterfaceDetailW(hDevInfo, ctypes.byref(interface_data), detail_buffer, req_size.value, None, None):
            # Extract wchar path after cbSize
            path = ctypes.wstring_at(ctypes.addressof(detail_buffer) + 4)
            if f"vid_{target_vid:04x}&pid_{target_pid:04x}".lower() in path.lower():
                dev_info = analyze_hid_device(path)
                if dev_info:
                    collections.append(dev_info)

    setupapi.SetupDiDestroyDeviceInfoList(hDevInfo)
    return collections

def analyze_hid_device(device_path):
    # Open with 0 desired access for querying attributes & preparsed data
    hDevice = kernel32.CreateFileW(
        device_path,
        0,
        FILE_SHARE_READ | FILE_SHARE_WRITE,
        None,
        OPEN_EXISTING,
        0,
        None
    )
    if hDevice == INVALID_HANDLE_VALUE:
        return None

    try:
        # 1. Attributes
        attrs = HIDD_ATTRIBUTES()
        attrs.Size = ctypes.sizeof(HIDD_ATTRIBUTES)
        hid.HidD_GetAttributes(hDevice, ctypes.byref(attrs))

        # 2. Strings
        str_buf = ctypes.create_unicode_buffer(256)
        mfg_str = str_buf.value if hid.HidD_GetManufacturerString(hDevice, str_buf, 256) else ""
        prod_str = str_buf.value if hid.HidD_GetProductString(hDevice, str_buf, 256) else ""
        serial_str = str_buf.value if hid.HidD_GetSerialNumberString(hDevice, str_buf, 256) else ""

        # 3. Preparsed Data
        pPreparsed = wintypes.LPVOID()
        if not hid.HidD_GetPreparsedData(hDevice, ctypes.byref(pPreparsed)):
            return None

        caps = HIDP_CAPS()
        hid.HidP_GetCaps(pPreparsed, ctypes.byref(caps))

        # 4. Button & Value Caps
        input_buttons = get_button_caps(pPreparsed, 0, caps.NumberInputButtonCaps)
        output_buttons = get_button_caps(pPreparsed, 1, caps.NumberOutputButtonCaps)
        feature_buttons = get_button_caps(pPreparsed, 2, caps.NumberFeatureButtonCaps)

        input_values = get_value_caps(pPreparsed, 0, caps.NumberInputValueCaps)
        output_values = get_value_caps(pPreparsed, 1, caps.NumberOutputValueCaps)
        feature_values = get_value_caps(pPreparsed, 2, caps.NumberFeatureValueCaps)

        # 5. Safe Feature Report Read
        feature_reports = {}
        if caps.FeatureReportByteLength > 0:
            # Collect report IDs associated with features
            feature_report_ids = set()
            for b in feature_buttons:
                feature_report_ids.add(b["ReportID"])
            for v in feature_values:
                feature_report_ids.add(v["ReportID"])
            if not feature_report_ids:
                feature_report_ids.add(0)

            for rid in feature_report_ids:
                buf = ctypes.create_string_buffer(caps.FeatureReportByteLength)
                buf[0] = rid
                # Attempt read-only GetFeature
                if hid.HidD_GetFeature(hDevice, buf, caps.FeatureReportByteLength):
                    feature_reports[f"ReportID_0x{rid:02x}"] = [int(b) for b in buf.raw]
                else:
                    feature_reports[f"ReportID_0x{rid:02x}"] = f"GetFeature error: {ctypes.GetLastError()}"

        hid.HidD_FreePreparsedData(pPreparsed)

        return {
            "DevicePath": device_path,
            "VendorID": f"0x{attrs.VendorID:04x}",
            "ProductID": f"0x{attrs.ProductID:04x}",
            "VersionNumber": f"0x{attrs.VersionNumber:04x}",
            "ManufacturerString": mfg_str,
            "ProductString": prod_str,
            "SerialNumberString": serial_str,
            "Caps": {
                "Usage": f"0x{caps.Usage:04x}",
                "UsagePage": f"0x{caps.UsagePage:04x}",
                "InputReportByteLength": caps.InputReportByteLength,
                "OutputReportByteLength": caps.OutputReportByteLength,
                "FeatureReportByteLength": caps.FeatureReportByteLength,
                "NumberLinkCollectionNodes": caps.NumberLinkCollectionNodes,
                "NumberInputButtonCaps": caps.NumberInputButtonCaps,
                "NumberInputValueCaps": caps.NumberInputValueCaps,
                "NumberOutputButtonCaps": caps.NumberOutputButtonCaps,
                "NumberOutputValueCaps": caps.NumberOutputValueCaps,
                "NumberFeatureButtonCaps": caps.NumberFeatureButtonCaps,
                "NumberFeatureValueCaps": caps.NumberFeatureValueCaps,
            },
            "InputButtonCaps": input_buttons,
            "InputValueCaps": input_values,
            "OutputButtonCaps": output_buttons,
            "OutputValueCaps": output_values,
            "FeatureButtonCaps": feature_buttons,
            "FeatureValueCaps": feature_values,
            "FeatureReports": feature_reports
        }
    finally:
        kernel32.CloseHandle(hDevice)

def get_button_caps(pPreparsed, report_type, count):
    if count == 0:
        return []
    arr = (HIDP_BUTTON_CAPS * count)()
    actual_count = wintypes.USHORT(count)
    # HidP_GetButtonCaps(ReportType, ButtonCaps, &ButtonCapsLength, PreparsedData)
    status = hid.HidP_GetButtonCaps(report_type, arr, ctypes.byref(actual_count), pPreparsed)
    res = []
    for i in range(actual_count.value):
        c = arr[i]
        d = {
            "UsagePage": f"0x{c.UsagePage:04x}",
            "ReportID": c.ReportID,
            "BitField": f"0x{c.BitField:04x}",
            "LinkCollection": c.LinkCollection,
            "IsRange": bool(c.IsRange),
            "IsAbsolute": bool(c.IsAbsolute)
        }
        if c.IsRange:
            d["Range"] = {
                "UsageMin": f"0x{c.u.Range.UsageMin:04x}",
                "UsageMax": f"0x{c.u.Range.UsageMax:04x}",
                "DataIndexMin": c.u.Range.DataIndexMin,
                "DataIndexMax": c.u.Range.DataIndexMax
            }
        else:
            d["NotRange"] = {
                "Usage": f"0x{c.u.NotRange.Usage:04x}",
                "DataIndex": c.u.NotRange.DataIndex
            }
        res.append(d)
    return res

def get_value_caps(pPreparsed, report_type, count):
    if count == 0:
        return []
    arr = (HIDP_VALUE_CAPS * count)()
    actual_count = wintypes.USHORT(count)
    status = hid.HidP_GetValueCaps(report_type, arr, ctypes.byref(actual_count), pPreparsed)
    res = []
    for i in range(actual_count.value):
        v = arr[i]
        d = {
            "UsagePage": f"0x{v.UsagePage:04x}",
            "ReportID": v.ReportID,
            "BitSize": v.BitSize,
            "ReportCount": v.ReportCount,
            "BitField": f"0x{v.BitField:04x}",
            "LinkCollection": v.LinkCollection,
            "LogicalMin": v.LogicalMin,
            "LogicalMax": v.LogicalMax,
            "IsRange": bool(v.IsRange),
            "HasNull": bool(v.HasNull)
        }
        if v.IsRange:
            d["Range"] = {
                "UsageMin": f"0x{v.u.Range.UsageMin:04x}",
                "UsageMax": f"0x{v.u.Range.UsageMax:04x}",
                "DataIndexMin": v.u.Range.DataIndexMin,
                "DataIndexMax": v.u.Range.DataIndexMax
            }
        else:
            d["NotRange"] = {
                "Usage": f"0x{v.u.NotRange.Usage:04x}",
                "DataIndex": v.u.NotRange.DataIndex
            }
        res.append(d)
    return res

def main():
    print("[*] Interrogating Windows HID Subsystem for VID 0x25A7, PID 0xFA67...")
    collections = enum_hid_devices(0x25A7, 0xFA67)
    print(f"[+] Found {len(collections)} HID collections.")

    out_file = Path(__file__).resolve().parent.parent / "captures" / "usb" / "hid_capabilities_extracted.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(collections, f, indent=2)

    print(f"[+] Complete capability dump saved to: {out_file}")

    for idx, c in enumerate(collections):
        caps = c["Caps"]
        print(f"\n--- Collection {idx+1} ---")
        print(f"  Path: {c['DevicePath']}")
        print(f"  UsagePage: {caps['UsagePage']} | Usage: {caps['Usage']}")
        print(f"  Lengths -> Input: {caps['InputReportByteLength']}, Output: {caps['OutputReportByteLength']}, Feature: {caps['FeatureReportByteLength']}")
        print(f"  Input Buttons: {len(c['InputButtonCaps'])}, Input Values: {len(c['InputValueCaps'])}")
        print(f"  Feature Reports: {list(c['FeatureReports'].keys())}")
        for r_id, r_data in c["FeatureReports"].items():
            print(f"    {r_id}: {r_data}")

if __name__ == "__main__":
    main()
