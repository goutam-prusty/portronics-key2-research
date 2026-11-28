"""
parse_raw_usb_descriptors.py
Parses raw USB Configuration, Interface, HID, and Endpoint descriptors
from raw_usb_config_descriptor.bin.
"""

from pathlib import Path
import struct

def parse_descriptors(data: bytes):
    offset = 0
    total_len = len(data)
    print(f"Total Descriptor Bytes: {total_len}\n")
    
    current_iface = None
    
    while offset < total_len:
        bLength = data[offset]
        if bLength == 0 or offset + bLength > total_len:
            break
        bDescType = data[offset + 1]
        chunk = data[offset : offset + bLength]
        
        # Types:
        # 1: Device, 2: Config, 4: Interface, 5: Endpoint, 0x21: HID
        if bDescType == 2: # Configuration
            wTotalLength, bNumInterfaces, bConfigurationValue, iConfiguration, bmAttributes, bMaxPower = struct.unpack("<HBBBBB", chunk[2:9])
            print(f"[Configuration Descriptor]")
            print(f"  wTotalLength:        {wTotalLength}")
            print(f"  bNumInterfaces:      {bNumInterfaces}")
            print(f"  bConfigurationValue: {bConfigurationValue}")
            print(f"  bmAttributes:        0x{bmAttributes:02X} (Bus Powered)")
            print(f"  bMaxPower:           {bMaxPower} ({bMaxPower * 2} mA)\n")
            
        elif bDescType == 4: # Interface
            bInterfaceNumber, bAlternateSetting, bNumEndpoints, bInterfaceClass, bInterfaceSubClass, bInterfaceProtocol, iInterface = struct.unpack("<BBBBBBB", chunk[2:9])
            current_iface = bInterfaceNumber
            print(f"[Interface Descriptor {bInterfaceNumber}]")
            print(f"  bAlternateSetting:   {bAlternateSetting}")
            print(f"  bNumEndpoints:       {bNumEndpoints}")
            print(f"  bInterfaceClass:     0x{bInterfaceClass:02X} ({'HID' if bInterfaceClass == 3 else 'Other'})")
            print(f"  bInterfaceSubClass:  0x{bInterfaceSubClass:02X} ({'Boot Interface' if bInterfaceSubClass == 1 else 'None'})")
            print(f"  bInterfaceProtocol:  0x{bInterfaceProtocol:02X} ({'Keyboard' if bInterfaceProtocol == 1 else 'Mouse' if bInterfaceProtocol == 2 else 'None'})")
            print(f"  iInterface:          {iInterface}\n")
            
        elif bDescType == 0x21: # HID
            bcdHID, bCountryCode, bNumDescriptors, bReportDescriptorType, wDescriptorLength = struct.unpack("<HBBBH", chunk[2:9])
            print(f"[HID Descriptor for Interface {current_iface}]")
            print(f"  bcdHID:                 0x{bcdHID:04X} (v{bcdHID>>8}.{(bcdHID>>4)&0xF}{bcdHID&0xF})")
            print(f"  bCountryCode:           {bCountryCode}")
            print(f"  bNumDescriptors:        {bNumDescriptors}")
            print(f"  bReportDescriptorType:  0x{bReportDescriptorType:02X} ({'Report' if bReportDescriptorType == 0x22 else 'Unknown'})")
            print(f"  wDescriptorLength:      {wDescriptorLength} bytes\n")
            
        elif bDescType == 5: # Endpoint
            bEndpointAddress, bmAttributes, wMaxPacketSize, bInterval = struct.unpack("<BBHB", chunk[2:7])
            ep_num = bEndpointAddress & 0x0F
            ep_dir = "IN" if (bEndpointAddress & 0x80) else "OUT"
            ep_type = ["Control", "Isochronous", "Bulk", "Interrupt"][bmAttributes & 0x03]
            print(f"[Endpoint Descriptor for Interface {current_iface}]")
            print(f"  bEndpointAddress:    0x{bEndpointAddress:02X} (EP {ep_num} {ep_dir})")
            print(f"  bmAttributes:        0x{bmAttributes:02X} ({ep_type})")
            print(f"  wMaxPacketSize:      {wMaxPacketSize} bytes")
            print(f"  bInterval:           {bInterval} ms\n")
            
        else:
            print(f"[Unknown Descriptor Type 0x{bDescType:02X}] len={bLength}: {chunk.hex()}\n")
            
        offset += bLength

def main():
    bin_path = Path(__file__).resolve().parent.parent / "captures" / "usb" / "raw_usb_config_descriptor.bin"
    with open(bin_path, "rb") as f:
        data = f.read()
    parse_descriptors(data)

if __name__ == "__main__":
    main()
