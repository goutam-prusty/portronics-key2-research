# Existing Protocol Implementations & Feasibility Evaluation

* **Target Device:** Portronics Key2 Combo (POR 372 / CX51762 / 25A7:FA67)
* **Date:** 2026-11-28
* **Status:** Complete Technical Review

---

## 1. Survey of Existing Open-Source Implementations

A thorough investigation of open-source repositories, driver databases, and reverse-engineering projects reveals how the broader developer community interacts with the Areson / CompX (`0x25A7`) peripheral ecosystem.

### 1.1 Operating System Level (Linux Kernel)
* **Standard Driver Stack:** Linux binds the device directly via `hid-generic` and `usbhid`. 
* **Input Subsystem Mapping:** Keystrokes map to standard Linux `evdev` events (`EV_KEY`), and multimedia keys route to `KEY_VOLUMEUP`, `KEY_VOLUMEDOWN`, `KEY_MUTE`, etc.
* **Absence of Custom Kernel Modules:** There is no dedicated kernel driver (e.g. no `hid-areson` or `hid-compx`) in the mainline Linux tree. Because the USB receiver converts all RF traffic into standard USB-IF HID reports, standard operating systems require zero custom drivers for basic functionality.

### 1.2 User-Space Peripheral Tools (USB HID Level)
Multiple community projects have reverse-engineered the vendor-defined HID collections (`0xFF01`, `0xFF02`, `0xFFBC`) on Areson/CompX gaming mice and keyboards:
1. **Redragon & UtechSmart Linux Utilities:**
   - Projects: `rajchauhan28/redragon-mouse-linux` (`m693ctl`), `Qehbr/m913-ctl`, `Es00bac/UtechSmart-Venus-Pro-Linux-MMO-Mouse-Utility`.
   - Mechanism: Issue raw `ioctl(HIDIOCSFEATURE)` or `hidraw` write operations to report IDs on Usage Page `0xFF02`.
   - Functionality: Configure DPI steps, RGB lighting modes, polling rates, and read onboard EEPROM macro configurations.
2. **Battery Status Monopolizers:**
   - Projects: `krisgfx9/Wireless-Device-Battery-Monitor`, `Fan4Metal/mouse_tray`, `HeyOkay/HaloBattery`.
   - Mechanism: Issue Feature Report queries (`Report ID 0x06`) or vendor command packets to poll battery percentages over the air.
   - Relevance to POR-372: Confirms the meaning of Feature Report `0x06` (`06 00 00 64 64 64 ED FE`) and the `0xFEED` firmware sentinel.

### 1.3 Over-the-Air RF Protocol Implementations
* **Historical Context (MouseJack & KeyKerberus):**
  - Vulnerability research initiatives (such as Bastille Research's *MouseJack* project) reverse-engineered numerous proprietary 2.4 GHz wireless protocols.
  - Successfully decoded protocols include:
    - Nordic Semiconductor `Enhanced ShockBurst` (nRF24L series)
    - Logitech `Unifying` / Quad-speed (nRF24 / TI CC254x based)
    - Microsoft 2.4 GHz wireless desktop protocols (Cypress / TI / Nordic based)
    - MosArt wireless transceivers
* **CompX / Areson OTA Protocol Status:**
  - **No public, off-the-shelf packet dissector or emulator currently exists for the CompX `CX51762` over-the-air RF protocol.**
  - CompX/Areson uses a closed, proprietary physical-layer packet structure, preamble, sync word (access code), channel hopping sequence, and CRC polynomial that has not been packaged into Wireshark or open-source software libraries.

---

## 2. Fundamental Architectural Feasibility: Can We Eliminate the Dongle via Software Alone?

The primary objective of this project is:
> *"Investigate whether we can eliminate the dedicated USB receiver of the Portronics Key2 Combo wireless keyboard."*

### 2.1 The Host Physical Layer (PHY) Incompatibility
A common misconception in wireless reverse engineering is that host software (e.g. custom Windows drivers, Linux kernel modules, or WebBluetooth scripts) can enable a PC's built-in wireless hardware to talk to a proprietary 2.4 GHz keyboard.

This is **physically and architecturally impossible** with standard PC hardware:

```
┌────────────────────────────────────────────────────────┐
│ PC Host Hardware Constraints                          │
├──────────────────────────┬─────────────────────────────┤
│ Integrated Wi-Fi Card    │ Strictly IEEE 802.11 a/b/g/ │
│ (Intel, Qualcomm, Realtek│ n/ac/ax/be. Hardware OFDM / │
│                          │ DSSS PHY. Cannot demodulate │
│                          │ low-rate GFSK packets.      │
├──────────────────────────┼─────────────────────────────┤
│ Integrated Bluetooth     │ Strictly Bluetooth Classic  │
│ Controller (BR/EDR/BLE)  │ (FHSS 1600 hops/s) or BLE   │
│                          │ (37 data + 3 adv channels). │
│                          │ Cannot arbitrary-hop or     │
│                          │ receive raw GFSK frames.    │
└──────────────────────────┴─────────────────────────────┘
                             ▲
                             │ (PHYSICAL INCOMPATIBILITY)
                             ▼
┌────────────────────────────────────────────────────────┐
│ Portronics Key2 (CX51762) Transmitter Architecture    │
├────────────────────────────────────────────────────────┤
│ • Proprietary 2.4 GHz GFSK Physical Layer              │
│ • Custom preamble & sync word (non-Bluetooth)          │
│ • Vendor-specific hopping sequence (e.g. 16 channels)  │
│ • Non-BLE payload framing and CRC                      │
└────────────────────────────────────────────────────────┘
```

### 2.2 Proof of Host PHY Incompatibility
1. **Preamble & Sync Word Synchronization:**
   - Standard Bluetooth controllers require a 4-byte Bluetooth Access Address (e.g., `0x8E89BED6` for advertising). The baseband hardware filters out any signal that does not match this hardware synchronization word.
   - The `CX51762` transmits proprietary sync words (typically 3 to 5 bytes) that are rejected by commercial Bluetooth radio hardware at the silicon baseband level before firmware ever sees the packet.
2. **Channel Hopping & Timing:**
   - Proprietary 2.4 GHz peripherals use custom, low-overhead frequency hopping algorithms (often hopping across 8, 16, or 24 discrete channels in the 2402–2480 MHz band) synchronized during pairing.
   - Built-in host Wi-Fi/Bluetooth chips cannot be commanded to follow custom frequency hopping schedules without custom baseband firmware, which is locked by silicon vendors (Intel, Broadcom, Realtek).

---

## 3. Viable Pathways to Dongle Elimination

Because purely host-side software cannot bridge the physical gap, eliminating the original USB receiver requires one of the following architectural approaches:

```mermaid
graph TD
    Goal["Objective: Eliminate Original USB Dongle (25A7:FA67)"]
    
    Goal --> PathA["Pathway 1: Multi-Protocol Hardware Bridge (Recommended)"]
    Goal --> PathB["Pathway 2: Internal Keyboard Controller Swap (Hardware Mod)"]
    Goal --> PathC["Pathway 3: Pure Software Host Driver (IMPOSSIBLE)"]
    
    PathA --> P1["Sniff OTA RF Packets via SDR / nRF52840"]
    P1 --> P2["Extract Sync Word, Channels & Framing"]
    P2 --> P3["Program Universal Dongle (e.g. nRF52840 USB Dongle) to emulate receiver or bridge to BLE"]
    
    PathB --> P4["Desolder CX51762 from FD-9300-ZM7.0 PCB"]
    P4 --> P5["Wire Matrix to BLE SoC (e.g. nRF52840 / Seeed XIAO BLE) running ZMK Firmware"]
    P5 --> P6["Native Bluetooth Connection to PC (Zero Dongles)"]
    
    style PathC fill:#ffcccc,stroke:#ff0000,stroke-width:2px;
    style PathA fill:#d4edda,stroke:#28a745,stroke-width:2px;
    style PathB fill:#fff3cd,stroke:#ffc107,stroke-width:2px;
```

### 3.1 Pathway 1: Multi-Protocol RF Bridge / Sniffer (Non-Invasive)
* **Concept:** Reverse engineer the over-the-air packets of `CX51762` using a Software-Defined Radio (SDR) or an nRF52840 development sniffer. Once the framing, sync word, and hopping sequence are known, implement a firmware receiver on a universal, inexpensive open-source dongle (e.g., an nRF52840 USB Dongle costing ~$10) that presents itself to the PC as standard USB HID or bridges the packets to Bluetooth LE.
* **Advantage:** Preserves the keyboard PCB and requires zero physical modification to the keyboard or original dongle.

### 3.2 Pathway 2: Keyboard SoC Replacement / ZMK Conversion (Invasive)
* **Concept:** Desolder `CX51762` from the `FD-9300-ZM7.0` board, map out the membrane matrix traces, and solder an open-source wireless microcontroller (such as a Seeed Studio XIAO nRF52840 or ESP32-C3) running ZMK or QMK wireless firmware.
* **Outcome:** Converts the keyboard into a true native Bluetooth Low Energy (BLE) keyboard that connects directly to the PC's built-in Bluetooth without any USB dongle whatsoever.
* **Disadvantage:** Destructive to the original `CX51762` circuit and requires soldering and trace tracing.

---

## 4. Summary Matrix of Existing Solutions

| Solution Category | Projects Evaluated | Feasibility for POR-372 | Why / Roadblock |
| :--- | :--- | :---: | :--- |
| **Host-Only Software** | Linux `hid-generic`, QMK, Windows Drivers | **0% (Infeasible)** | Host Wi-Fi/BT hardware cannot receive proprietary 2.4 GHz GFSK physical layer. |
| **Vendor HID Tools** | `redragon-mouse-linux`, `HaloBattery` | **Useful for diagnostics only** | Can read feature report `0x06` from original dongle; cannot receive RF directly. |
| **Off-the-Shelf RF Decoders** | MouseJack, Bastille Research, URH | **Requires custom protocol definition** | Nordic and Logitech protocols exist; CompX/Areson `CX51762` OTA protocol is unmapped. |
| **Custom RF Bridge (nRF52840 / SDR)** | Custom SDR capture -> nRF52 bridge | **100% Technically Feasible** | Requires passive SDR RF capture to extract sync word, channels, and framing. |
| **BLE SoC Controller Swap** | ZMK Firmware on nRF52840 / XIAO | **100% Technically Feasible** | Replaces CX51762 entirely; true native BLE connection. |
