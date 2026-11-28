"""
query_string_descriptors.py
Queries all available USB String Descriptors (Index 0 through 10) from the
connected 25A7:FA67 receiver via the parent root hub IOCTL.
"""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path
from query_usb_descriptors import (
    USB_HUB_GUID, SP_DEVICE_INTERFACE_DATA, USB_NODE_CONNECTION_INFORMATION_EX,
    USB_DESCRIPTOR_REQUEST, IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX,
    IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION, setupapi, kernel32
)

def get_string_descriptor(hHub, port, string_index, lang_id=0x0409):
    req = USB_DESCRIPTOR_REQUEST()
    req.ConnectionIndex = port
    req.SetupPacket_bmRequestType = 0x80  # Device to Host, Standard, Device
    req.SetupPacket_bRequest = 0x06       # GET_DESCRIPTOR
    # wValue: (Descriptor Type << 8) | Index -> Type 0x03 is STRING
    req.SetupPacket_wValue = (0x03 << 8) | (string_index & 0xFF)
    req.SetupPacket_wIndex = lang_id if string_index != 0 else 0
    req.SetupPacket_wLength = 255
    
    ret_desc = wintypes.DWORD(0)
    success = kernel32.DeviceIoControl(
        hHub,
        IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION,
        ctypes.byref(req),
        ctypes.sizeof(req),
        ctypes.byref(req),
        ctypes.sizeof(req),
        ctypes.byref(ret_desc),
        None
    )
    
    if success and ret_desc.value > 12:
        actual_len = ret_desc.value - 12
        raw_data = bytes(req.Data[:actual_len])
        if len(raw_data) >= 2:
            desc_len = raw_data[0]
            desc_type = raw_data[1]
            if desc_type == 0x03 and desc_len <= len(raw_data):
                if string_index == 0:
                    # Array of 16-bit LANGIDs
                    langids = [int.from_bytes(raw_data[i:i+2], "little") for i in range(2, desc_len, 2)]
                    return {"RawHex": raw_data.hex(), "LANGIDs": [f"0x{l:04X}" for l in langids]}
                else:
                    text = raw_data[2:desc_len].decode("utf-16le", errors="replace")
                    return {"RawHex": raw_data.hex(), "Text": text}
        return {"RawHex": raw_data.hex(), "Unparsed": True}
    return None

def main():
    hDevInfo = setupapi.SetupDiGetClassDevsW(ctypes.byref(USB_HUB_GUID), None, None, 0x12)
    interface_data = SP_DEVICE_INTERFACE_DATA()
    interface_data.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
    index = 0

    results = {}

    while setupapi.SetupDiEnumDeviceInterfaces(hDevInfo, None, ctypes.byref(USB_HUB_GUID), index, ctypes.byref(interface_data)):
        index += 1
        req_size = wintypes.DWORD(0)
        setupapi.SetupDiGetDeviceInterfaceDetailW(hDevInfo, ctypes.byref(interface_data), None, 0, ctypes.byref(req_size), None)
        
        detail_buffer = ctypes.create_string_buffer(req_size.value)
        cbSize = wintypes.DWORD(8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 5)
        ctypes.memmove(detail_buffer, ctypes.byref(cbSize), ctypes.sizeof(cbSize))
        
        if setupapi.SetupDiGetDeviceInterfaceDetailW(hDevInfo, ctypes.byref(interface_data), detail_buffer, req_size.value, None, None):
            hub_path = ctypes.wstring_at(ctypes.addressof(detail_buffer) + 4)
            hHub = kernel32.CreateFileW(hub_path, 0, 1 | 2, None, 3, 0, None)
            if hHub == ctypes.c_void_p(-1).value:
                continue

            for port in range(1, 31):
                conn_info = USB_NODE_CONNECTION_INFORMATION_EX()
                conn_info.ConnectionIndex = port
                bytes_returned = wintypes.DWORD(0)
                
                success = kernel32.DeviceIoControl(
                    hHub,
                    IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX,
                    ctypes.byref(conn_info),
                    ctypes.sizeof(conn_info),
                    ctypes.byref(conn_info),
                    ctypes.sizeof(conn_info),
                    ctypes.byref(bytes_returned),
                    None
                )
                
                if success:
                    desc = conn_info.DeviceDescriptor
                    if desc.idVendor == 0x25A7 and desc.idProduct == 0xFA67:
                        print(f"[+] Found receiver at Port {port}")
                        
                        # Query string index 0 (LANGID)
                        s0 = get_string_descriptor(hHub, port, 0)
                        results["String_0_LANGIDs"] = s0
                        print(f"  String Index 0: {s0}")
                        
                        # Query string indices 1 through 10
                        for s_idx in range(1, 11):
                            s = get_string_descriptor(hHub, port, s_idx)
                            if s:
                                results[f"String_{s_idx}"] = s
                                print(f"  String Index {s_idx}: {s}")
                                
                        out_file = Path(__file__).resolve().parent.parent / "captures" / "usb" / "string_descriptors.json"
                        with open(out_file, "w", encoding="utf-8") as f:
                            json.dump(results, f, indent=2)
                        print(f"[+] String descriptors written to: {out_file}")
                        
                        kernel32.CloseHandle(hHub)
                        setupapi.SetupDiDestroyDeviceInfoList(hDevInfo)
                        return
            kernel32.CloseHandle(hHub)
    setupapi.SetupDiDestroyDeviceInfoList(hDevInfo)

if __name__ == "__main__":
    main()
