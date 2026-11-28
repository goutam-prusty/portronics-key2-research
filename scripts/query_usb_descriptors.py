"""
query_usb_descriptors.py
Attempts to read raw USB descriptors directly from the parent USB Hub using
IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX and IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION.
"""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path

setupapi = ctypes.windll.setupapi
kernel32 = ctypes.windll.kernel32

class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", wintypes.BYTE * 8)
    ]

# GUID_DEVINTERFACE_USB_HUB: {f18a0e88-c30c-11d0-8815-00a0c906bed8}
USB_HUB_GUID = GUID(0xf18a0e88, 0xc30c, 0x11d0, (wintypes.BYTE * 8)(0x88, 0x15, 0x00, 0xa0, 0xc9, 0x06, 0xbe, 0xd8))

class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("InterfaceClassGuid", GUID),
        ("Flags", wintypes.DWORD),
        ("Reserved", ctypes.POINTER(wintypes.ULONG))
    ]

# Function declarations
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

kernel32.DeviceIoControl.argtypes = [
    ctypes.c_void_p, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
    wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID
]
kernel32.DeviceIoControl.restype = wintypes.BOOL

kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
kernel32.CloseHandle.restype = wintypes.BOOL

IOCTL_USB_GET_NODE_CONNECTION_INFORMATION_EX = 0x220448
IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION = 0x220410

# USB descriptor structures
class USB_DEVICE_DESCRIPTOR(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("bLength", wintypes.BYTE),
        ("bDescriptorType", wintypes.BYTE),
        ("bcdUSB", wintypes.USHORT),
        ("bDeviceClass", wintypes.BYTE),
        ("bDeviceSubClass", wintypes.BYTE),
        ("bDeviceProtocol", wintypes.BYTE),
        ("bMaxPacketSize0", wintypes.BYTE),
        ("idVendor", wintypes.USHORT),
        ("idProduct", wintypes.USHORT),
        ("bcdDevice", wintypes.USHORT),
        ("iManufacturer", wintypes.BYTE),
        ("iProduct", wintypes.BYTE),
        ("iSerialNumber", wintypes.BYTE),
        ("bNumConfigurations", wintypes.BYTE)
    ]

class USB_NODE_CONNECTION_INFORMATION_EX(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("ConnectionIndex", wintypes.ULONG),
        ("DeviceDescriptor", USB_DEVICE_DESCRIPTOR),
        ("CurrentConfigurationValue", wintypes.BYTE),
        ("Speed", wintypes.BYTE),
        ("DeviceIsHub", wintypes.BOOLEAN),
        ("DeviceAddress", wintypes.USHORT),
        ("NumberOfOpenPipes", wintypes.ULONG),
        ("ConnectionStatus", wintypes.ULONG),
        # 32 pipes maximum
        ("PipeList", wintypes.BYTE * (32 * 6))
    ]

class USB_DESCRIPTOR_REQUEST(ctypes.Structure):
    _pack_ = 1
    _fields_ = [
        ("ConnectionIndex", wintypes.ULONG),
        ("SetupPacket_bmRequestType", wintypes.BYTE),
        ("SetupPacket_bRequest", wintypes.BYTE),
        ("SetupPacket_wValue", wintypes.USHORT),
        ("SetupPacket_wIndex", wintypes.USHORT),
        ("SetupPacket_wLength", wintypes.USHORT),
        ("Data", wintypes.BYTE * 2048)
    ]

def main():
    print("[*] Enumerating USB Hubs to query raw descriptors for 25A7:FA67...")
    hDevInfo = setupapi.SetupDiGetClassDevsW(ctypes.byref(USB_HUB_GUID), None, None, 0x12)
    if hDevInfo == ctypes.c_void_p(-1).value or not hDevInfo:
        print("Failed to get USB hubs.")
        return

    interface_data = SP_DEVICE_INTERFACE_DATA()
    interface_data.cbSize = ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
    index = 0
    found_target = False

    while setupapi.SetupDiEnumDeviceInterfaces(hDevInfo, None, ctypes.byref(USB_HUB_GUID), index, ctypes.byref(interface_data)):
        index += 1
        req_size = wintypes.DWORD(0)
        setupapi.SetupDiGetDeviceInterfaceDetailW(hDevInfo, ctypes.byref(interface_data), None, 0, ctypes.byref(req_size), None)
        
        detail_buffer = ctypes.create_string_buffer(req_size.value)
        cbSize = wintypes.DWORD(8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 5)
        ctypes.memmove(detail_buffer, ctypes.byref(cbSize), ctypes.sizeof(cbSize))
        
        if setupapi.SetupDiGetDeviceInterfaceDetailW(hDevInfo, ctypes.byref(interface_data), detail_buffer, req_size.value, None, None):
            hub_path = ctypes.wstring_at(ctypes.addressof(detail_buffer) + 4)
            hHub = kernel32.CreateFileW(hub_path, 0x80000000 | 0x40000000, 1 | 2, None, 3, 0, None)
            if hHub == ctypes.c_void_p(-1).value:
                # Try without write access
                hHub = kernel32.CreateFileW(hub_path, 0, 1 | 2, None, 3, 0, None)
            if hHub == ctypes.c_void_p(-1).value:
                continue

            # Check ports 1 through 30 on this hub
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
                        found_target = True
                        print(f"[+] Found receiver at Hub: {hub_path}")
                        print(f"    Port: {port}")
                        print(f"    VID: 0x{desc.idVendor:04x}, PID: 0x{desc.idProduct:04x}, bcdDevice: 0x{desc.bcdDevice:04x}")
                        print(f"    Speed: {conn_info.Speed} (1=Low, 2=Full, 3=High)")
                        print(f"    Open Pipes: {conn_info.NumberOfOpenPipes}")
                        
                        # Request Configuration Descriptor (wValue = 0x0200)
                        req = USB_DESCRIPTOR_REQUEST()
                        req.ConnectionIndex = port
                        req.SetupPacket_bmRequestType = 0x80
                        req.SetupPacket_bRequest = 0x06  # GET_DESCRIPTOR
                        req.SetupPacket_wValue = 0x0200  # Configuration 0
                        req.SetupPacket_wIndex = 0
                        req.SetupPacket_wLength = 2048
                        
                        ret_desc = wintypes.DWORD(0)
                        success_desc = kernel32.DeviceIoControl(
                            hHub,
                            IOCTL_USB_GET_DESCRIPTOR_FROM_NODE_CONNECTION,
                            ctypes.byref(req),
                            ctypes.sizeof(req),
                            ctypes.byref(req),
                            ctypes.sizeof(req),
                            ctypes.byref(ret_desc),
                            None
                        )
                        
                        raw_bytes = []
                        if success_desc and ret_desc.value > 12:
                            data_len = ret_desc.value - 12
                            raw_bytes = list(req.Data[:data_len])
                            print(f"[+] Retrieved {data_len} bytes of Raw Configuration Descriptor!")
                            
                            out_file = Path(__file__).resolve().parent.parent / "captures" / "usb" / "raw_usb_config_descriptor.bin"
                            with open(out_file, "wb") as f_bin:
                                f_bin.write(bytes(raw_bytes))
                            print(f"[+] Written to {out_file}")
                        else:
                            print(f"[-] Could not retrieve config descriptor directly (err={ctypes.GetLastError()})")

                        # Save structured findings
                        res_data = {
                            "HubPath": hub_path,
                            "Port": port,
                            "DeviceDescriptor": {
                                "bLength": desc.bLength,
                                "bDescriptorType": desc.bDescriptorType,
                                "bcdUSB": f"0x{desc.bcdUSB:04x}",
                                "bDeviceClass": desc.bDeviceClass,
                                "bDeviceSubClass": desc.bDeviceSubClass,
                                "bDeviceProtocol": desc.bDeviceProtocol,
                                "bMaxPacketSize0": desc.bMaxPacketSize0,
                                "idVendor": f"0x{desc.idVendor:04x}",
                                "idProduct": f"0x{desc.idProduct:04x}",
                                "bcdDevice": f"0x{desc.bcdDevice:04x}",
                                "iManufacturer": desc.iManufacturer,
                                "iProduct": desc.iProduct,
                                "iSerialNumber": desc.iSerialNumber,
                                "bNumConfigurations": desc.bNumConfigurations
                            },
                            "Speed": conn_info.Speed,
                            "NumberOfOpenPipes": conn_info.NumberOfOpenPipes,
                            "RawConfigDescriptorHex": bytes(raw_bytes).hex() if raw_bytes else None
                        }
                        
                        summary_file = Path(__file__).resolve().parent.parent / "captures" / "usb" / "raw_usb_descriptors.json"
                        with open(summary_file, "w", encoding="utf-8") as f_json:
                            json.dump(res_data, f_json, indent=2)
                        print(f"[+] Summary saved to {summary_file}")
                        break
            kernel32.CloseHandle(hHub)
            if found_target:
                break
    setupapi.SetupDiDestroyDeviceInfoList(hDevInfo)

if __name__ == "__main__":
    main()
