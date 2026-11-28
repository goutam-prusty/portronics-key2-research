# Project Plan: Portronics Key2 (POR 372) Reverse Engineering

## Objectives & Success Criteria

* **Primary Objective:** Determine the technical feasibility of eliminating or replacing the proprietary USB nano-receiver of the Portronics Key2 wireless keyboard.
* **Secondary Objective:** Document the RF PHY layer, packet structure, hopping scheme, pairing protocol, and keystroke encryption (if present).
* **Tertiary Objective:** Specify and construct a proof-of-concept custom receiver using open-source hardware/firmware (e.g. ESP32, nRF52840, or SDR).

---

## Phased Execution Roadmap

```mermaid
flowchart TD
    P1[Phase 1: Project Setup & Baseline Scaffolding] --> P2[Phase 2: USB Receiver Analysis]
    P2 --> P3[Phase 3: Hardware & Chip Identification]
    P3 --> P4[Phase 4: Toolchain & Software Architecture]
    P4 --> P5[Phase 5: RF Protocol Capture & Demodulation]
    P5 --> P6[Phase 6: Custom Receiver PoC Implementation]

    style P1 fill:#d4edda,stroke:#28a745
    style P2 fill:#fff3cd,stroke:#ffc107
    style P3 fill:#f8d7da,stroke:#dc3545
```

### Phase 1: Project Setup & Baseline Research (Completed)
- [x] Create standardized project directory structure.
- [x] Query live OS USB PnP stack to confirm VID/PID and connected state.
- [x] Investigate regulatory records (BIS R-41123927) and OEM supply chain (Dongguan Lingjie).
- [x] Evaluate REA (`morluto/rea`) MCP server capabilities and Antigravity integration.
- [x] Formulate initial hardware identification plan and cheapest next experiment.

### Phase 2: USB Receiver Identification & HID Descriptors (Completed)
- [x] Dump full USB configuration descriptors, interface descriptors, and HID report descriptors via native Hub IOCTL.
- [x] Characterize Endpoint 1 (Keyboard IN interrupt, 8-byte, 10ms) and Endpoint 2 (Mouse/Vendor IN interrupt, 8-byte, 2ms).
- [x] Disassemble complete 57-byte Interface 0 and 215-byte Interface 1 HID Report Descriptors.
- [x] Map exact keystroke, modifier, and multimedia scancode payloads to HID reports.
- [x] Query read-only vendor feature report (Report ID 6 -> telemetry + `0xFEED` magic sentinel).
- [x] Implement native zero-install Raw Input listener (`scripts/capture_live_hid.py`).
- [x] Compile deep technical report: `findings/hid_deep_analysis.md`.

### Phase 3: Hardware Identification & Non-Destructive Teardown
- [x] Inspect keyboard casing, battery compartment, and internal labeling.
- [x] Perform non-destructive physical teardown of keyboard chassis.
- [x] Analyze PCB markings: `FD-9300-ZM7.0`, `VER:1.0`, `2018-07-09` (Dongguan Lingjie / 富德 FD).
- [x] Transcribe full 4-line main IC marking: `CX51762` / `HFK748` / `RBGEJ9000` / `L192B`.
- [x] Analyze power circuitry: `U3 + L1` verified as inductive step-up boost converter topology (voltage unmeasured).
- [x] Analyze resonator: `X1` confirmed as 2-pin quartz crystal unit with dual load caps (frequency unmeasured).
- [x] Trace antenna geometry: Meandered Inverted-F (MIFA) PCB trace antenna with LC matching network.
- [x] Compile revised hardware architecture report: `findings/verified_hardware_architecture.md`.
- [ ] Measure DC voltage across output capacitor of U3 with DMM to determine exact boosted VCC rail.
- [x] Phase 4A: Non-invasive USB receiver investigation (strings, low-speed PHY, timing analysis, vendor collections).
- [x] Fingerprint analysis of VID 0x25A7 / PID 0xFA67 (Areson/CompX ecosystem & literature cross-reference).
- [x] Disassemble Feature Report 0x06 (decoded telemetry & 0xFEED CompX firmware sentinel).
- [x] Survey existing open-source protocol implementations & evaluate host-only software feasibility.
- [x] Note on receiver integrity: Non-destructive constraint enforced (receiver remains 100% intact and functional).
- [x] Phase 5: Zero-budget hardware and protocol investigation.
  - [x] Laptop radio inventory (HP Victus 16-e0xxx, Realtek RTL8852AE Wi-Fi 6 + Bluetooth 5.2).
  - [x] Android phone radio audit (Samsung Galaxy A55 5G / Exynos 1480).
  - [x] Diagnostic and promiscuous capabilities audit (Netsh wireless capabilities, Windows ETW, Android HCI snoop).
  - [x] Hardware limitation proofs (PHY modulation mismatch, hardware access address correlation barrier, mask-ROM silicon).
  - [x] Global codebase, forum, and Chinese source research for CX51762 / FD-9300 / CompX / Areson.
  - [x] Protocol disqualification analysis (MouseJack, Logitech Unifying, Nordic ESB).
  - [x] Deliverables: `zero_budget_radio_inventory.md`, `laptop_radio_capabilities.md`, `android_radio_capabilities.md`, `software_only_feasibility.md`, `final_zero_budget_feasibility.md`.
- [ ] Measure DC voltage across output capacitor of U3 with DMM to determine exact boosted VCC rail.
- [ ] Measure DC voltage across output capacitor of U3 with DMM to determine exact boosted VCC rail.

### Phase 4: Reverse-Engineering Toolchain Setup
- [ ] Review and obtain approval for necessary software dependencies:
  - Wireshark + USBPcap (USB HID report capture)
  - Universal Radio Hacker (URH) or GNU Radio (RF capture and packet slicing)
  - Ghidra (firmware disassembly if ROM/Flash dump is obtained)
  - REA MCP server (agent-assisted binary / disassembly navigation)
- [ ] Select appropriate RF capture hardware based on verified PHY parameters.

### Phase 5: RF Protocol Investigation
- [ ] Confirm center frequencies and hopping pattern (baseline 2403.85 MHz - 2479.85 MHz across 16 channels).
- [ ] Capture raw IQ packets using SDR or sniffing hardware.
- [ ] Determine preamble length, sync word / access address, packet length field, payload, CRC/checksum.
- [ ] Determine Device ID field and pairing negotiation mechanism.
- [ ] Map keystroke scancodes to RF payload bytes (single key press, hold, release matrix).
- [ ] Verify whether packets contain encryption, rolling counters, or obfuscation (XOR masking).

### Phase 6: Receiver Implementation
- [ ] Formulate receiver software architecture (Python decoder prototype -> Embedded C/C++ firmware).
- [ ] Implement RF packet receiving on microcontroller / SDR with matched GFSK PHY.
- [ ] Translate received RF packets to standard USB HID Keyboard reports.
- [ ] Validate latency, key rollover, release timing, and battery power management.
