# Synthesis: RF Architecture & Protocol Hypotheses (POR-372 / CX51762)

* **Date:** 2026-11-28
* **Authors:** Hardware Reverse Engineering & RF Analysis Team
* **Target:** Portronics Key2 Combo (POR 372 / FD-9300 / CX51762)

---

## 1. Physical Layer (PHY) Hypotheses

Based on Dongguan Lingjie 2ANBU FCC certifications, CompX/Areson receiver architecture, and CX51762 component verification:

| Parameter | Hypothesized / Confirmed Specification | Confidence |
| :--- | :--- | :---: |
| **Frequency Band** | 2.4 GHz ISM Band ($2400.0\text{ MHz} - 2483.5\text{ MHz}$) | 100% |
| **Operating Frequency Range** | $2403.85\text{ MHz} - 2479.85\text{ MHz}$ | 95% |
| **Channel Count** | 16 discrete channels | 95% |
| **Channel Spacing** | Non-uniform or uniform pseudo-random grid (~2 MHz to 5 MHz spacing) | 90% |
| **Modulation Scheme** | **GFSK** (Gaussian Frequency Shift Keying, frequency deviation $\approx \pm 250\text{ kHz}$) | 95% |
| **Air Data Rate** | **1 Mbps** (standard for budget office combos) | 90% |
| **TX Output Power** | $\approx 0\text{ dBm}$ ($1\text{ mW}$) to $+3\text{ dBm}$ (effective range $\approx 10\text{ meters}$) | 90% |
| **Frequency Hopping Strategy** | Adaptive Frequency Hopping (AFH) or retry-based channel progression on unacknowledged packet | 85% |

---

## 2. Over-the-Air Packet Structure Hypothesis

Modern CompX / Areson 2.4 GHz keyboard SoCs follow a standardized packet framing architecture derived from enhanced 8051 baseband engines:

```text
+----------+---------------+----------------+----------------+---------------------+------------+
| Preamble | Access Address| Packet Control | Device/Pair ID | HID Payload Data    | CRC-16     |
| (1 byte) | (4-5 bytes)   | (1-2 bytes)    | (2-4 bytes)    | (8-9 bytes)         | (2 bytes)  |
+----------+---------------+----------------+----------------+---------------------+------------+
```

### Detailed Field Breakdown:
1. **Preamble (8 bits):**
   - Alternating bit pattern (`0xAA` or `0x55`) to synchronize the receiver's bit slicer and AGC.
2. **Access Address / Sync Word (32 to 40 bits):**
   - High-autocorrelation sync word. In paired mode, this word often incorporates a factory prefix combined with a unique dongle pairing address.
3. **Packet Control Field (8 to 16 bits):**
   - Payload length (6 bits).
   - Packet sequence counter (2 bits) for duplicate packet rejection.
   - ACK request bit (1 bit).
4. **Device / Link Identifier (16 to 32 bits):**
   - Differentiates keyboard packets from mouse packets (since the single USB dongle receives both).
   - In Phase 2, we proved that the receiver routes keyboard data to Interface 0 and mouse data to Interface 1; this multiplexing is keyed by this over-the-air device ID.
5. **HID Scancode Payload (8 bytes):**
   - Byte 0: Modifier key bitmask (`0xE0–0xE7`).
   - Byte 1: Reserved / Flags.
   - Bytes 2–7: 6-key array of pressed USB HID usage codes.
   - Note: The payload bytes match the exact 8-byte layout of Interface 0 discovered in Phase 2!
6. **Integrity Check (CRC-16, 16 bits):**
   - Standard polynomial (e.g., CRC-16-CCITT $x^{16} + x^{12} + x^5 + 1$ or CRC-16-IBM).

---

## 3. Evaluation of Tooling & REA MCP Integration

### 3.1 Role of REA (`morluto/rea`) and Ghidra:
* **Current State:** Because CX51762 is an integrated SoC without an external SPI flash chip, firmware cannot be dumped via a simple SPI flash reader clip (like a SOIC-8 clip).
* **Firmware Extraction Paths:**
  1. *Test Pad / Factory Interface Probing:* If test pads (`TP_CLK`, `TP_DAT`) expose an SWD, 8051 2-wire C2, or UART factory interface, dumping the on-chip OTP/ROM may be possible.
  2. *USB Dongle Firmware Dumping:* The USB receiver dongle (`25A7:FA67`) also runs an 8051/ARM core and contains the exact reciprocal packet decoding firmware!
* **REA MCP Utility:** If a firmware dump is obtained, REA's Ghidra bridge can decompile the 8051 binary directly, allowing an AI agent to inspect the exact disassembly of the packet construction routine, frequency table, and CRC polynomial without guessing.

### 3.2 RF Capture Tools (Universal Radio Hacker & SDR):
* **Universal Radio Hacker (URH):** Can ingest raw IQ samples from an SDR (HackRF One, RTL-SDR with upconverter, etc.), demodulate GFSK at 1 Mbps, automatically find the preamble/sync word, and highlight differing bit sequences between key presses.
* **GNU Radio:** Provides real-time channelized monitoring across all 16 channels if wideband SDR capture is utilized.

---

## 4. Key Takeaways & Strategic Conclusions

1. **The Teardown Disproved the "Multi-Chip" Assumption:**
   - There is no separate RF transceiver (no nRF24, no separate RF front-end).
   - CX51762 handles both matrix scanning and 2.4 GHz GFSK transmission in a single piece of silicon.
2. **The Teardown Disproved the "Generic RF" Hypothesis:**
   - The board and chip are a turnkey OEM platform manufactured by **Dongguan Lingjie (FD / 富德)** using a **CompX / Areson (`CX51762`)** custom SoC.
   - The hardware pairing mechanism (`ESC + =+` on power-up) confirms standard CompX firmware behavior.
3. **The Path to Eliminating the Dongle:**
   - Because CX51762 is an 8051 SoC running proprietary CompX GFSK framing, eliminating the dongle requires:
     * *Either* building a software receiver using a programmable 2.4 GHz GFSK radio (e.g. nRF52840, ESP32, or SDR) matching its 16 hopping channels and packet format.
     * *Or* replacing the PCB controller inside the keyboard with an open-source wireless controller (e.g. ESP32-C3 / nRF52840 running standard Bluetooth LE or QMK).
