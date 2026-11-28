# Portronics Key2 Combo Wireless Reverse Engineering

## Project Overview

* **Target Device:** Portronics Key2 Combo Wireless Keyboard (Model: POR 372)
* **Regulatory Marking:** BIS R-41123927 (Batch: 1119)
* **OEM Manufacturer:** Dongguan Lingjie Electronics & Technology Co., Ltd. (China)
* **Original Bundle:** Wireless TKL Multimedia Keyboard + Optical Mouse (Mouse damaged/absent)
* **Transceiver / Connectivity:** Proprietary 2.4 GHz ISM wireless with dedicated USB nano receiver
* **Goal:** Investigate whether the dedicated USB receiver can be eliminated or replaced by a custom open receiver (e.g. ESP32, nRF52, or generic SDR/BLE peripheral), or integrated into an open-source wireless receiving stack.

---

## Directory Structure

```text
portronics-key2-research/
├── README.md               # Project overview and high-level status
├── PROJECT_PLAN.md         # Phased research plan and milestone gates
├── findings/               # Detailed technical findings with confidence levels
│   ├── usb_receiver.md
│   ├── por372_regulatory_oem.md
│   ├── rea_compatibility_evaluation.md
│   ├── hid_deep_analysis.md
│   ├── verified_hardware_architecture.md
│   ├── noninvasive_receiver_investigation.md
│   ├── usb_fingerprint_analysis.md
│   ├── existing_protocol_implementations.md
│   ├── zero_budget_radio_inventory.md
│   ├── laptop_radio_capabilities.md
│   ├── android_radio_capabilities.md
│   ├── software_only_feasibility.md
│   └── final_zero_budget_feasibility.md
├── hardware/               # Teardown logs, chip pinouts, PCB photos & schematics
│   └── hardware_analysis.md
├── captures/
│   ├── usb/                # USB descriptors, PnP dumps, USBPcap traffic
│   └── radio/              # Raw IQ samples, demodulated bits, protocol captures
├── scripts/                # Analysis scripts (USB dumpers, protocol decoders)
│   ├── get_usb_info.ps1
│   └── inspect_usb_receiver.py
├── experiments/            # Controlled experiment logs (reproducibility & failed tests)
└── references/             # Datasheets, FCC filings, regulatory records, links
    └── references.md
```

---

## Technical Baseline Summary

| Parameter | Confirmed Value | Evidence / Source | Confidence Level |
| :--- | :--- | :--- | :--- |
| **USB VID / PID** | `0x25A7` / `0xFA67` | Live Windows PnP Device Enumeration | High (100%) |
| **USB Bus Reported String** | `2.4G Receiver` | USB Descriptors / PnP query | High (100%) |
| **USB Speed** | Low-Speed (1.5 Mbps) | USB Hub Connection Info IOCTL | High (100%) |
| **USB Endpoints** | EP 1 IN (8B, 10ms), EP 2 IN (8B, 2ms) | Raw USB Configuration Descriptor | High (100%) |
| **HID Descriptors** | Interface 0 (57B), Interface 1 (215B) | Raw GET_DESCRIPTOR bus queries | High (100%) |
| **Vendor Magic Byte** | `0xFEED` in Feature Report 0x06 | HidD_GetFeature read | High (100%) |
| **USB Host Driver** | Standard Microsoft `input.inf` (HID class) | Windows Device Manager / PnP | High (100%) |
| **OEM Manufacturer** | Dongguan Lingjie Electronics & Tech Co., Ltd. (富德 FD) | BIS R-41123927 Import records & PCB code `FD-9300` | High (100%) |
| **PCB Identifier** | `FD-9300-ZM7.0` (VER: 1.0, 2018-07-09) | Physical PCB silkscreen observation | High (100%) |
| **Main IC Markings** | `CX51762` / `HFK748` / `RBGEJ9000` / `L192B` | Direct physical package transcription | High (100%) |
| **Main IC Architecture** | Single-chip keyboard controller + integrated 2.4G RF | Direct matrix and antenna routing without 2nd IC | High (95%) |
| **Power Management** | U3 (SOT-23) + L1 Inductor (DC-DC Step-Up Boost) | Circuit topology from 1.5V single cell | High (95%) |
| **Clock Reference** | X1 Metal-Can 2-pin Quartz Crystal Unit | Physical component marked X1 beside SoC | High (100% crystal / Freq: Unknown) |
| **Antenna** | Integrated Meandered Inverted-F (MIFA) PCB Trace | Copper trace routing with ground clearance | High (100%) |
| **OEM FCC Grantee Code** | `2ANBU` | FCC Filings Database | High (95%) |
| **RF Frequency Band** | 2403.85 MHz – 2479.85 MHz (16 Channels) | FCC ID 2ANBU-K213 filings (OEM baseline) | Hypothesis (Pending RF capture) |
| **Modulation** | GFSK (Gaussian Frequency Shift Keying) | FCC Test Reports for Lingjie 2.4G keyboards | Hypothesis (Pending RF capture) |

---

## Working Rules & Research Ethics

1. **Evidence-Based Conclusions:** Every finding must cite explicit empirical evidence (captures, register dumps, regulatory records) and declare an explicit confidence level.
2. **No Hardware Assumptions:** Never assume specific silicon (e.g. Nordic nRF24) without photographic or architectural proof.
3. **Approval Gates:** No dependencies installed and no hardware purchased without prior explanation and explicit user approval.
4. **RF Safety & Compliance:** Passive sniffing only; no rogue transmissions or interference with 2.4 GHz environments.
