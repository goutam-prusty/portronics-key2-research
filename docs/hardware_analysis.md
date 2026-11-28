# Hardware Identification & Teardown Plan: Portronics Key2 (POR-372)

## 1. Known vs Hypothesized Hardware Attributes

### Confirmed Attributes (Evidence: Physical Device & OS Enumeration)
* **USB Interface VID/PID:** `0x25A7` / `0xFA67` (Areson Technology Corp / CompX).
* **Device Descriptor:** `2.4G Receiver` (Composite USB HID device).
* **OEM Origin:** Dongguan Lingjie Electronics & Technology Co., Ltd. (BIS R-41123927).
* **Power Supply:** Single AAA / AA cell (typically 1.5V alkaline, boosted via internal boost converter to ~2.2V-3.0V, or 3.0V from 2x AAA).

### High-Probability Hypotheses (Evidence: Lingjie 2ANBU FCC Filings & 25A7 Receiver Schematics)
* **RF Modulation:** GFSK (Gaussian Frequency Shift Keying).
* **Operating Frequency Range:** 2403.85 MHz – 2479.85 MHz.
* **Channel Architecture:** 16 discrete hopping channels spaced between 2 MHz and 5 MHz.
* **On-Air Data Rate:** 1 Mbps or 2 Mbps.
* **RF Transceiver Chipset Candidates:**
  1. **Beken Corporation SoCs:** e.g., BK2425, BK2535, BK2452 (extremely common in 25A7-based dongles and Dongguan Lingjie keyboards).
  2. **Areson Proprietary Controller:** e.g., AR6000 / CompX series (often a rebranded or co-packaged Beken core with masked 8051 MCU).
  3. **Telink Semiconductor:** e.g., TLSR8232 / TLSR8368 (frequently used in Lingjie multi-mode keyboards).
  4. **Panchip / Si24R1:** XN297 / XN297L (low-cost 2.4 GHz transceivers).

---

## 2. Hardware Identification Plan (Step-by-Step)

### Step 2.1: Non-Destructive External Inspection
1. Inspect the battery bay of the keyboard. Check under the battery label for model numbers, revision numbers, or QA stamps.
2. Note the battery configuration (1x AAA, 2x AAA, or 1x AA).
3. Check for any external pairing button or power switch on the underside.

### Step 2.2: Keyboard Teardown
1. Locate chassis fasteners: Check rubber feet and adhesive label corners for hidden screws (typically small Phillips #0 or #00).
2. Carefully unclip the plastic chassis snaps using a plastic pry tool / spudger.
3. Inspect internal components without disturbing the membrane matrix alignment:
   - **Main Controller PCB:** Note whether it is a rigid PCB with through-hole/SMD ICs, or a chip-on-board (COB) black epoxy blob.
   - **Antenna:** Observe the PCB trace antenna (meander line or inverted-F) and nearby crystal oscillator (typically 12.000 MHz, 16.000 MHz, or 24.000 MHz).
   - **Silkscreen Markings:** Note PCB part numbers, revision codes, date codes, and OEM model numbers.

### Step 2.3: IC Package & Pinout Examination
* If a package with visible markings exists (e.g. SOP-16, TSSOP-20, QFN-24, QFN-32):
  - Document all marking lines (manufacturer logo, part number, date code).
  - Cross-reference with datasheets for Beken, Areson, Telink, and Panchip.
* If a Chip-on-Board (COB / epoxy blob) is used:
  - Pin-count and pad layout analysis will be required to deduce the pinout (crystal pins, VDD, GND, RF output, matrix rows/columns).

### Step 2.4: USB Receiver Inspection
* The USB receiver is an ultra-compact "nano" dongle.
* External metal shield can be carefully pried or slid off to expose the internal tiny PCB.
* Check whether the receiver uses an integrated USB-RF SoC (e.g., BK2425 in USB mode, or MA60H/MA62 series) or a separate USB MCU + transceiver.
* *Constraint Reminder:* Do not damage the receiver, as it serves as the working reference ground truth for RF transmission.
