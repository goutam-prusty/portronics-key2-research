# Laptop Radio Capabilities & Technical Evaluation (HP Victus 16-e0xxx)

* **Host Machine:** HP Victus by HP Laptop 16-e0xxx
* **Operating System:** Windows 11 Home / Pro (Build 22631 / 26100)
* **Investigation Objective:** Determine whether built-in laptop radios can observe, demodulate, or receive Portronics Key2 (POR 372 / CX51762) keyboard transmissions without additional hardware.
* **Date:** 2026-11-28
* **Status:** Complete Technical Assessment

---

## 1. Laptop Radio Inventory

### 1.1 Wi-Fi Subsystem
* **Device Name:** `Realtek RTL8852AE WiFi 6 802.11ax PCIe Adapter`
* **Manufacturer:** Realtek Semiconductor Corp.
* **Driver Version:** `6001.10.353.0` (Date: 22-12-2022)
* **Driver File:** `oem17.inf` (`rtwlane.sys`)
* **Physical Bus:** PCI Express (PCIe)
* **Supported Radio Standards:** 802.11a / 802.11b / 802.11g / 802.11n / 802.11ac / 802.11ax
* **Supported Frequency Bands:** 2.4 GHz (2400–2483.5 MHz) and 5 GHz (5150–5850 MHz)
* **MIMO Configuration:** 2x2 Spatial Streams (Tx / Rx)

### 1.2 Bluetooth Subsystem
* **Device Name:** `Realtek Wireless Bluetooth Adapter`
* **Manufacturer:** Realtek Semiconductor Corp.
* **Hardware ID:** `USB\VID_0BDA&PID_2852\00E04C000001`
* **Driver Version:** `1.9.1051.3004` (Date: 09-12-2022)
* **Physical Bus:** Internal USB 2.0 (connected to root hub)
* **Specification Compliance:** Bluetooth 5.2 / Bluetooth Low Energy (BLE)

---

## 2. Wi-Fi Diagnostic & Promiscuous Capabilities Audit

Direct interrogation of the native Wi-Fi stack via `netsh wlan show wirelesscapabilities` and `netsh wlan show drivers` reveals the exact diagnostic features supported by the RTL8852AE hardware and driver:

```text
Wireless Device Capabilities:
    Network monitor mode                        : Not supported
    Promiscuous Mode                            : Not Supported
    Soft AP                                     : Not supported
    Hosted network supported                    : No
    IHV Extensibility Module Configured         : Not Supported
    WDI Version (Windows)                       : 0.1.1.13
    WDI Version (IHV)                           : 0.1.1.12
```

### Technical Evaluation: Why Wi-Fi Cannot Receive the Keyboard
1. **Modulation Incompatibility:**
   * The Realtek RTL8852AE hardware demodulator is hard-wired for **OFDM** (Orthogonal Frequency Division Multiplexing) and **DSSS** (Direct Sequence Spread Spectrum with Barker/CCK spreading).
   * The Portronics Key2 transmits continuous-phase **GFSK** (Gaussian Frequency Shift Keying) at 1 Mbps.
   * The Wi-Fi PHY correlators look exclusively for 802.11 preambles (Short Training Field / Long Training Field). Any non-802.11 GFSK signal is treated as out-of-spec in-band RF interference and filtered out by the analog baseband receiver before symbol slicing.
2. **Channel Bandwidth Incompatibility:**
   * Standard 802.11 channels occupy a minimum bandwidth of **20 MHz** (or 40/80 MHz).
   * The `CX51762` proprietary transmission occupies a narrowband channel bandwidth of approximately **1 MHz to 2 MHz**.
3. **Absence of Raw I/Q Sample Streaming:**
   * Unlike Software-Defined Radios (SDRs) which pass raw analog-to-digital converter (ADC) samples to user space, commercial PCIe Wi-Fi cards perform all demodulation inside closed silicon. The RTL8852AE does not expose any raw sample interface or SDR mode to the host OS.
4. **Driver Constraint:**
   * The driver explicitly reports `Network monitor mode: Not supported` and `Promiscuous Mode: Not Supported`. Even if monitor mode were enabled under Linux via the experimental `rtw89` driver, monitor mode captures only valid 802.11 MAC frames, not arbitrary RF energy.

---

## 3. Bluetooth Diagnostic & Sniffing Capabilities Audit

The laptop's Bluetooth adapter is an internal USB controller (`0BDA:2852`) managed by the standard Windows Bluetooth driver stack (`bthport.sys`, `bthleenum.sys`).

### 3.1 Bluetooth HCI Snoop Logging (Windows ETW)
* Windows provides diagnostic Bluetooth packet logging via Event Tracing for Windows (ETW) using the provider `Microsoft-Windows-BTH-BTHPORT`.
* **Capability:** Captures Host Controller Interface (HCI) commands, events, and L2CAP/ATT data buffers exchanged across the internal USB bus between the Windows Bluetooth stack and the Realtek Bluetooth controller firmware.
* **Fatal Limitation:** The HCI interface operates *above* the Bluetooth Link Layer and Physical Layer. It only sees packets that have already been successfully acquired, demodulated, validated against the Bluetooth CRC, and matched against a standard Bluetooth Access Address by the Realtek hardware.

### 3.2 The Hardware Access Address Correlator Barrier
* In Bluetooth Low Energy, all physical-layer advertising packets MUST begin with the standardized 32-bit Access Address:
  $$\text{Access Address}_{\text{adv}} = \text{0x8E89BED6}$$
* The Realtek Bluetooth baseband contains dedicated hardware correlators that scan incoming RF bursts. If the first 32 bits after the preamble do not match `0x8E89BED6` (or an active connection's 32-bit Access Address), the hardware correlator immediately terminates packet reception and clears the Rx FIFO.
* The Portronics Key2 (`CX51762`) uses a **proprietary CompX sync word** (typically 24 to 40 bits long, with a non-Bluetooth preamble).
* Consequently, the Realtek Bluetooth silicon rejects every Key2 transmission at the physical layer. The firmware never sees the packet, and zero HCI events are generated.

### 3.3 Lack of Frequency Parking / Promiscuous GFSK Mode
* Standard commercial Bluetooth controllers follow a rigid, hardware-timed frequency hopping sequence (FHSS) across 79 channels (Classic) or 40 channels (BLE).
* Realtek's public driver and standard firmware do NOT expose vendor HCI commands allowing the radio to "park" on a single channel in continuous receive mode and output raw demodulated bits.

---

## 4. Feasibility Summary for Laptop Radios

| Approach | Required Hardware | Software Dependencies | Technical Roadblock | Cost | Probability of Success |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Wi-Fi Monitor Mode Sniffing** | Realtek RTL8852AE | Wireshark / Npcap | Wi-Fi PHY rejects GFSK; no raw I/Q streaming; monitor mode unsupported in Windows driver. | ₹0 | **0%** (Impossible) |
| **Bluetooth HCI Snoop Logging** | Realtek BT (0BDA:2852) | Windows ETW / Wireshark | HCI logs only post-demodulated Bluetooth packets; hardware drops non-Bluetooth preambles. | ₹0 | **0%** (Impossible) |
| **Custom Realtek Radio Firmware** | Realtek RTL8852AE | Proprietary Realtek SDK (NDA) | Firmware is signed/locked; no public SDR firmware exists for RTL8852AE. | ₹0 | **0%** (Infeasible) |

**Conclusion:** The host laptop's internal Wi-Fi and Bluetooth radios cannot be used to observe or receive the Portronics Key2 keyboard transmissions.
