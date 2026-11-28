# REA (Reverse Engineer Anything) Evaluation & Tooling Assessment

## 1. Evaluation of `morluto/rea`

* **Repository:** `https://github.com/morluto/rea`
* **Architecture:** Model Context Protocol (MCP) server (`io.github.morluto/rea`) + CLI tool (`rea-agents` npm package).
* **Primary Scope:** Software reverse engineering assistant bridging AI agents to static/dynamic analysis tools.

### Capabilities:
1. **Decompilation & Disassembly Bridges:** Bridges agents to Ghidra, Hopper, and IDA Pro via IPC scripts.
2. **Binary Inspection:** Extracts symbols, imports/exports, functions, cross-references, and pseudo-C decompilation.
3. **Application Layer Analysis:** Unpacks and analyzes JavaScript, Electron ASAR packages, and .NET assemblies.
4. **Structured Evidence:** Returns structured JSON evidence with confidence ratings and limitations.

### Compatibility with Google Antigravity:
* **Protocol Compatibility:** Antigravity natively supports the Model Context Protocol (MCP) over `stdio`. REA runs as a standard Node.js stdio MCP server.
* **Agent Integration:** Antigravity agents can interact with REA tools directly when registered in MCP configuration (`antigravity.json` or plugin).

### Relevance to Current Hardware/RF Investigation:
* **RF Limitation:** REA **cannot** capture, record, or demodulate radio frequency signals. It is purely a software and binary analysis framework.
* **Applicability to Project:**
  - **Firmware Analysis (High Utility in later phase):** If we dump the microcontroller/transceiver flash or ROM from the keyboard or receiver, REA’s Ghidra bridge can directly assist in decompiling and mapping the firmware's RF packet creation routines, CRC polynomial, and hopping logic.
  - **PC Software Analysis (Medium Utility):** If an Areson/Lingjie pairing utility or flashing tool is discovered, REA can decompile its binary to extract vendor command codes.

---

## 2. Tooling Matrix for Wireless Reverse Engineering

| Tool | Category | Role in Project | Status |
| :--- | :--- | :--- | :--- |
| **PowerShell / Python (Standard Lib)** | OS Inspection | USB descriptor dumping & device enumeration | Active (Zero-dependency) |
| **Wireshark + USBPcap** | Software (Host USB) | Capturing live USB HID reports and timing | Proposed (Requires approval) |
| **Universal Radio Hacker (URH)** | Software (RF Protocol) | Demodulation, preamble detection, packet slicing | Proposed (Requires approval) |
| **GNU Radio** | Software (SDR DSP) | Advanced IQ signal processing & decoding | Proposed (Requires approval) |
| **Ghidra** | Software (Decompiler) | Firmware disassembly (8051, ARM Cortex-M) | Proposed (Requires approval) |
| **REA (`morluto/rea`)** | Agent MCP Tool | AI-driven disassembly inspection via Ghidra | Evaluated / Ready when needed |

---

## 3. Hardware Requirements Assessment

| Hardware Category | Device Candidates | Cost | Feasibility / Recommendation |
| :--- | :--- | :--- | :--- |
| **RF Capture (SDR)** | **HackRF One** (1 MHz – 6 GHz) | \$100 – \$300 | High capability, wideband 2.4 GHz capture. Recommended if SDR available. |
| **RF Capture (Low-Cost Dongle)** | **nRF52840 Dongle** | ~\$10 – \$15 | Excellent if modulation/framing is nRF24/BLE-compatible. Limited if proprietary framing differs. |
| **Embedded PoC Receiver** | **ESP32-C3 / ESP32-S3** | ~\$4 – \$6 | High capability (USB native, 2.4 GHz radio, promiscuous mode or external SPI RF module). |
| **Teardown & Probing** | **Multimeter + USB Logic Analyzer (24MHz 8-ch)** | ~\$10 – \$15 | Essential for tracing matrix test pads, SPI/UART bus, and crystal frequency. |
| **Incompatible Hardware** | **RTL-SDR v3/v4** | ~\$30 | **NOT COMPATIBLE:** Tuning limit is ~1.7 GHz; cannot tune to 2.4 GHz ISM band. |
