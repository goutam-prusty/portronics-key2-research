"""
disassemble_hid_descriptors.py
Disassembles raw USB HID report descriptor binaries into canonical human-readable
USB-IF itemized markup.
"""

from pathlib import Path

ITEM_TYPES = {
    0: "Main",
    1: "Global",
    2: "Local",
    3: "Reserved"
}

MAIN_TAGS = {
    0x8: "Input",
    0x9: "Output",
    0xA: "Collection",
    0xB: "Feature",
    0xC: "End Collection"
}

GLOBAL_TAGS = {
    0x0: "Usage Page",
    0x1: "Logical Minimum",
    0x2: "Logical Maximum",
    0x3: "Physical Minimum",
    0x4: "Physical Maximum",
    0x5: "Unit Exponent",
    0x6: "Unit",
    0x7: "Report Size",
    0x8: "Report ID",
    0x9: "Report Count",
    0xA: "Push",
    0xB: "Pop"
}

LOCAL_TAGS = {
    0x0: "Usage",
    0x1: "Usage Minimum",
    0x2: "Usage Maximum",
    0x3: "Designator Index",
    0x4: "Designator Minimum",
    0x5: "Designator Maximum",
    0x7: "String Index",
    0x8: "String Minimum",
    0x9: "String Maximum",
    0xA: "Delimiter"
}

USAGE_PAGES = {
    0x01: "Generic Desktop",
    0x02: "Simulation Controls",
    0x03: "VR Controls",
    0x04: "Sport Controls",
    0x05: "Game Controls",
    0x06: "Generic Device Controls",
    0x07: "Keyboard/Keypad",
    0x08: "LEDs",
    0x09: "Button",
    0x0A: "Ordinal",
    0x0B: "Telephony",
    0x0C: "Consumer",
    0x0D: "Digitizers",
    0x0E: "Haptics",
    0xFF01: "Vendor-defined (0xFF01)",
    0xFF02: "Vendor-defined (0xFF02)",
    0xFFBC: "Vendor-defined (0xFFBC)"
}

def disassemble(raw: bytes) -> str:
    lines = []
    i = 0
    indent = 0
    current_page = 0
    
    while i < len(raw):
        b0 = raw[i]
        if b0 == 0xFE: # Long item (rare)
            size = raw[i+1]
            tag = raw[i+2]
            val = raw[i+3 : i+3+size]
            lines.append(f"{'  '*indent}0xFE Long Item tag=0x{tag:02X} len={size}: {val.hex()}")
            i += 3 + size
            continue
            
        bSize = b0 & 0x03
        if bSize == 3:
            bSize = 4
        bType = (b0 >> 2) & 0x03
        bTag = (b0 >> 4) & 0x0F
        
        chunk = raw[i+1 : i+1+bSize]
        val = 0
        if bSize == 1:
            val = chunk[0]
        elif bSize == 2:
            val = int.from_bytes(chunk, "little", signed=False)
        elif bSize == 4:
            val = int.from_bytes(chunk, "little", signed=False)
            
        raw_hex = raw[i : i+1+bSize].hex().upper()
        desc = ""
        
        if bType == 0: # Main
            name = MAIN_TAGS.get(bTag, f"Main_0x{bTag:02X}")
            if name == "End Collection":
                indent = max(0, indent - 1)
            desc = f"{name} ({val:#x})"
            if name == "Collection":
                c_types = {0: "Physical", 1: "Application", 2: "Logical", 3: "Report", 4: "Named Array", 5: "Usage Switch", 6: "Usage Modifier"}
                desc = f"Collection ({c_types.get(val, hex(val))})"
            elif name in ("Input", "Output", "Feature"):
                flags = []
                flags.append("Constant" if (val & 1) else "Data")
                flags.append("Variable" if (val & 2) else "Array")
                flags.append("Relative" if (val & 4) else "Absolute")
                if val & 8: flags.append("Wrap")
                if val & 16: flags.append("NonLinear")
                if val & 32: flags.append("NoPreferred")
                if val & 64: flags.append("NullState")
                if val & 128: flags.append("Volatile")
                if val & 256: flags.append("BufferedBytes")
                desc = f"{name} ({', '.join(flags)})"
                
        elif bType == 1: # Global
            name = GLOBAL_TAGS.get(bTag, f"Global_0x{bTag:02X}")
            if name == "Usage Page":
                current_page = val
                desc = f"Usage Page ({USAGE_PAGES.get(val, hex(val))})"
            elif name in ("Logical Minimum", "Physical Minimum"):
                signed_val = int.from_bytes(chunk, "little", signed=True)
                desc = f"{name} ({signed_val})"
            else:
                desc = f"{name} ({val})"
                
        elif bType == 2: # Local
            name = LOCAL_TAGS.get(bTag, f"Local_0x{bTag:02X}")
            desc = f"{name} ({val:#x})"
            
        lines.append(f"{raw_hex:<12} {'  '*indent}{desc}")
        
        if bType == 0 and MAIN_TAGS.get(bTag) == "Collection":
            indent += 1
            
        i += 1 + bSize
        
    return "\n".join(lines)

def main():
    p0 = Path(__file__).resolve().parent.parent / "captures" / "usb" / "interface0_report_desc.bin"
    p1 = Path(__file__).resolve().parent.parent / "captures" / "usb" / "interface1_report_desc.bin"
    
    out_txt = Path(__file__).resolve().parent.parent / "captures" / "usb" / "hid_report_descriptors_disassembly.txt"
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write("=================================================================\n")
        f.write("USB Interface 0: Keyboard HID Report Descriptor (57 bytes)\n")
        f.write("=================================================================\n\n")
        f.write(disassemble(p0.read_bytes()))
        f.write("\n\n")
        f.write("=================================================================\n")
        f.write("USB Interface 1: Composite Mouse & Vendor HID Report Descriptor (215 bytes)\n")
        f.write("=================================================================\n\n")
        f.write(disassemble(p1.read_bytes()))
        f.write("\n")
        
    print(f"[+] Disassembled report descriptors written to {out_txt}")
    with open(out_txt, "r", encoding="utf-8") as f:
        print(f.read())

if __name__ == "__main__":
    main()
