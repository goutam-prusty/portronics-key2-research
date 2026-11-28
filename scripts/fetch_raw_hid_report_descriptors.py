"""
fetch_raw_hid_report_descriptors.py
Queries the exact raw HID report descriptor bytes from the USB Hub using
GET_DESCRIPTOR (0x2200) requests directed to Interface 0 and Interface 1.
"""

import ctypes
from ctypes import wintypes
from pathlib import Path
from query_usb_descriptors import (
    USB_HUB_GUID, SP_DEVICE_INTERFACE_DATA, USB_NODE_CONNECTION_INFORMATION_EX,
    USB_DESCRIPTOR_REQUEST, IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX,
    IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION, setupapi, kernel32
)

def get_hid_report_descriptor(hHub, port, iface_num, desc_len):
    req = USB_DESCRIPTOR_REQUEST()
    req.ConnectionIndex = port
    req.SetupPacket_bmRequestType = 0x81  # Standard Interface Request
    req.SetupPacket_bRequest = 0x06       # GET_DESCRIPTOR
    req.SetupPacket_wValue = 0x2200       # HID Report Descriptor (type 0x22, index 0)
    req.SetupPacket_wIndex = iface_num    # Interface Number
    req.SetupPacket_wLength = desc_len
    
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
        return bytes(req.Data[:actual_len])
    else:
        err = ctypes.GetLastError()
        print(f"[-] Failed for Interface {iface_num} (len={desc_len}, err={err})")
        return None

def main():
    hDevInfo = setupapi.SetupDiGetClassDevsW(ctypes.byref(USB_HUB_GUID), None, None, 0x12)
    interface_data = SP_DEVICE_INTERFACE_DATA()
    interface_data.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
    index = 0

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
                        
                        # Interface 0: 57 bytes
                        rep0 = get_hid_report_descriptor(hHub, port, 0, 57)
                        if rep0:
                            print(f"[+] Interface 0 Report Descriptor ({len(rep0)} bytes):")
                            print(f"    Hex: {rep0.hex()}")
                            out_p0 = Path(__file__).resolve().parent.parent / "captures" / "usb" / "interface0_report_desc.bin"
                            out_p0.write_bytes(rep0)
                            print(f"    Saved to: {out_p0}")
                        
                        # Interface 1: 215 bytes
                        rep1 = get_hid_report_descriptor(hHub, port, 1, 215)
                        if rep1:
                            print(f"[+] Interface 1 Report Descriptor ({len(rep1)} bytes):")
                            print(f"    Hex: {rep1.hex()}")
                            out_p1 = Path(__file__).resolve().parent.parent / "captures" / "usb" / "interface1_report_desc.bin"
                            out_p1.write_bytes(rep1)
                            print(f"    Saved to: {out_p1}")
                        
                        kernel32.CloseHandle(hHub)
                        setupapi.SetupDiDestroyDeviceInfoList(hDevInfo)
                        return

            kernel32.CloseHandle(hHub)
    setupapi.SetupDiDestroyDeviceInfoList(hDevInfo)

if __name__ == "__main__":
    main()
