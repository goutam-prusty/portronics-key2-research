# Verified Hardware Architecture & Forensic Analysis (POR-372 / CX51762)

* **Document Version:** 2.0 (Phase 3B Forensic Verification)
* **Target Board:** Portronics Key2 Combo Keyboard Mainboard
* **Date:** 2026-11-28
* **Status:** Rigorous Classification (Facts vs. Supported Inferences vs. Hypotheses)

---

## 1. Classification of Hardware Findings

To maintain strict scientific integrity, all findings are categorized into three distinct evidentiary classes:
1. **Confirmed Facts:** Directly observed from physical hardware, live bus captures, or official regulatory registers.
2. **Supported Inferences:** Deductions with strong contextual and physical evidence, with explicit confidence ratings.
3. **Hypotheses / Retracted Assertions:** Inferences previously stated without direct proof, now strictly isolated as unverified hypotheses.

```mermaid
graph TD
    subgraph Confirmed Facts
        F1["IC Marking: CX51762 / HFK748 / RBGEJ9000 / L192B"]
        F2["PCB: FD-9300-ZM7.0, VER:1.0, 2018-07-09"]
        F3["OEM: Dongguan Lingjie (BIS R-41123927)"]
        F4["Receiver: VID 25A7, PID FA67, Low-Speed USB"]
        F5["X1: 2-pin Metal-can Quartz Crystal with 2 Load Caps (No markings)"]
        F6["No secondary RF transceiver IC on board"]
        F7["Direct membrane matrix routing to CX51762"]
    end

    subgraph Supported Inferences
        I1["U3 + L1 is a DC-DC Step-Up Boost Converter (95%)"]
        I2["CX51762 integrates both Controller and RF Radio (95%)"]
        I3["X1 provides RF PLL reference & system clock (90%)"]
    end

    subgraph Hypotheses Pending Verification
        H1["Silicon manufacturer is CompX / Areson"]
        H2["MCU core is an 8051"]
        H3["Modulation is GFSK on 2403.85–2479.85 MHz"]
        H4["X1 frequency is 12, 16, or 24 MHz"]
        H5["U3 output voltage is exactly 3.0V"]
        H6["Pairing combo is ESC + ="]
    end
```

---

## 2. Component Forensic Analysis

### 2.1 Main Controller IC (U1)
* **Physical Package:** Multi-pin packaged surface mount IC (typically SOP-28 / SSOP-28 / QFP-32).
* **Transcribed Markings:**
  - `Line 1:` **`CX51762`**
  - `Line 2:` **`HFK748`**
  - `Line 3:` **`RBGEJ9000`**
  - `Line 4:` **`L192B`**

#### Forensic Marking Breakdown:
1. **`CX51762` (Primary Device Identifier):**
   - Independent verification: Matches community repair teardowns of Joyaccess 2.4G wireless keyboards (`KB2US`) manufactured by Dongguan Lingjie.
   - Functional role: Acts as the master controller for the keyboard matrix and RF transmission.
   - Public documentation status: Proprietary ASIC. No public manufacturer datasheet, pinout table, or register map exists online.
2. **`HFK748` (Wafer Fab / Foundry Lot Identifier):**
   - Format matches standard semiconductor foundry lot tracking codes (e.g. TSMC, SMIC, or Silan fab run).
3. **`RBGEJ9000` (Mask ROM / Customer Firmware Code):**
   - Format corresponds to custom mask-ROM firmware identification or OEM build revision for Dongguan Lingjie / 富德.
4. **`L192B` (Date Code & Assembly Lot):**
   - Correlates with assembly in **2019, Week 2** (or Week 19, Lot 2B).
   - Strongly corroborates the physical product label marking: **`Batch: 1119`** (November 2019 / Week 11 2019) on a PCB laid out in **July 2018 (`2018-07-09`)**.

---

### 2.2 PCB Circuit Topology & Subsystems

#### A. Power Management Circuit (U3, L1)
* **Confirmed Physical Elements:**
  - Battery input leads: Red (`BAT+`, 1.5V nominal) and Black (`BAT-`, GND).
  - Active device: `U3` in an SOT-23 package (3-pin or 5-pin).
  - Passive component: `L1` (SMD power inductor).
  - Input and output ceramic filter capacitors.
* **Topology Deduction (Supported Inference - Confidence: 95%):**
  - The circuit is an **inductive step-up (boost) DC-DC converter**.
  - *Engineering Proof:* A single 1.5V alkaline cell decays to 0.9V–1.0V during discharge. CMOS radio transceivers, crystal oscillator inverters, and microcontroller logic cells require at least 1.8V to 2.2V to operate. A step-down (buck) or linear (LDO) topology cannot produce a usable operating voltage from a 0.9V–1.5V source. An inductive boost converter ($V_{out} > V_{in}$) is physically necessary.
* **Correction regarding Output Voltage (Hypothesis):**
  - The assertion that U3 outputs *exactly 3.0V* is **unverified**. While 3.0V is typical for this class of circuit, the actual operating rail could be 2.2V, 2.5V, or 3.3V. Physical DMM measurement is required.

#### B. Clock Generation Circuit (X1)
* **Confirmed Physical Elements:**
  - Component `X1`: Hermetically sealed 2-pin metal can.
  - No visible frequency stamping on top lid.
  - Flanked by two discrete ceramic SMD capacitors connected to ground plane.
  - Both pins route directly into adjacent pins of `CX51762`.
* **Resonator Type (Confirmed Fact):**
  - This is a **quartz crystal unit (XTAL)** configured in a fundamental-mode Pierce oscillator circuit, NOT a 3-pin ceramic resonator.
* **Correction regarding Frequency (Hypothesis):**
  - Previous claims that X1 operates at 12 MHz, 16 MHz, or 24 MHz are **unproven hypotheses**. The exact fundamental frequency is currently **UNKNOWN**.

#### C. Radio & Antenna Subsystem
* **Confirmed Physical Elements:**
  - **Single-Chip Architecture:** There is **no secondary RF transceiver IC** (e.g. no nRF24, no Beken BK2401) on the board.
  - Direct trace routing connects an RF output pin on `CX51762` through a discrete LC/Pi passive matching network to an integrated copper PCB trace antenna along the board edge.
* **Antenna Type:** Meandered Inverted-F (MIFA) / serpentine monopole printed antenna.
* **Modulation & Channel Scheme (Hypotheses):**
  - Modulation (GFSK) and channel range (2403.85–2479.85 MHz) are high-probability hypotheses derived from FCC filings of the same manufacturer (`2ANBU`), but have not been measured on the air for this board.

---

## 3. Examination of Related OEM Documentation (FCC ID: 2ANBU-K213)

A direct comparative review of regulatory filings for **`2ANBU-K213`** (Dongguan Lingjie 2.4G Wireless Keyboard) reveals:

| Parameter | FCC Filing 2ANBU-K213 | Portronics POR-372 (FD-9300) | Comparative Analysis |
| :--- | :--- | :--- | :--- |
| **Applicant** | Dongguan Lingjie Electronics & Tech | Dongguan Lingjie (BIS R-41123927) | **Identical OEM manufacturer** |
| **Filing Date** | August 2023 / 2025 | PCB Dated: July 2018 | `2ANBU-K213` is a newer product iteration |
| **Operating Band** | 2403.85 MHz – 2479.85 MHz | Unverified over the air | Candidate baseline for RF protocol |
| **Channels** | 16 discrete channels | Unverified over the air | Candidate baseline for RF protocol |
| **Modulation** | GFSK | Unverified over the air | Standard for Lingjie 2.4G platforms |
| **Antenna Gain** | 0.58 dBi (PCB Antenna) | PCB Trace Antenna | Similar printed antenna design |
| **Schematics / BOM** | Held under FCC confidentiality | Proprietary | Component-level cross-check unavailable via FCC public portal |

*Engineering Conclusion:* While `2ANBU-K213` proves that Dongguan Lingjie designs 2.4G keyboards around a 16-channel GFSK architecture, the 5-year gap between PCB designs (2018 vs. 2023) precludes assuming identical silicon without independent RF or visual confirmation.

---

## 4. USB Receiver Investigation Plan

Because consumer wireless combos frequently use asymmetric silicon (e.g., an OTP keyboard transmitter SoC paired with a flash/mask-ROM USB receiver MCU):

### Confirmed Receiver Parameters (from Phase 2 USB captures):
* **VID / PID:** `0x25A7` / `0xFA67` (REV: `0710`)
* **Product String:** `"2.4G Receiver"`
* **USB Class:** Composite HID (Interface 0: Boot Keyboard, Interface 1: Mouse + Multimedia + Vendor)
* **Bus Speed:** Low-Speed (1.5 Mbps)
* **Telemetry Magic Word:** `0xFEED` in Feature Report ID 6

### Dedicated Receiver Forensic Plan:
1. **Physical Decapping of the USB Dongle:**
   - The plastic grip of the USB nano-receiver is typically snap-fitted or lightly glued over the metal USB-A connector frame.
   - Non-destructively separate the plastic housing to expose the miniature internal PCB.
2. **Inspection of Receiver Silicon:**
   - Determine whether the receiver uses a single integrated USB-RF SoC (e.g., CompX/Areson `CX5160`, Beken `BK2425`, or Telink) or a two-chip solution (USB MCU + RF receiver).
   - Document all marking lines, package type, and any crystal markings present on the receiver PCB.
3. **Request:** A high-resolution photograph of the decapped USB receiver PCB is requested to identify the receiver-side silicon.

---

## 5. Audit of Previous Hypotheses

| Previous Assertion | Current Status | Supporting Evidence | Missing Evidence Required for Confirmation |
| :--- | :---: | :--- | :--- |
| **CX51762 manufactured by CompX/Areson** | **Hypothesis** | Receiver is VID `0x25A7` (Areson), string `CX` | Official datasheet, manufacturer logo, or die photo |
| **CX51762 has an 8051 core** | **Hypothesis** | `CX51` naming convention common for 8051 | Firmware disassembly or register map |
| **CX51762 integrates a GFSK radio** | **Supported Inference (95%)** | No external RF chip; trace goes to antenna | Over-the-air spectrum measurement |
| **Keyboard uses 16-channel hopping** | **Hypothesis** | Derived from Lingjie `2ANBU-K213` filing | RF channel occupancy capture during typing |
| **RF range is 2403.85–2479.85 MHz** | **Hypothesis** | Derived from Lingjie `2ANBU-K213` filing | SDR frequency measurement of carrier |
| **X1 operates at 12, 16, or 24 MHz** | **Hypothesis** | Standard PLL reference frequencies | Frequency counter / oscilloscope probe or DMM |
| **U3 and L1 output 3.0V** | **Hypothesis** | Boost topology proven; forum claims 3V | DMM voltage measurement across output cap |
| **Pairing sequence is `ESC + =+`** | **Hypothesis** | Joyaccess KB2US manual procedure | Empirical test on this specific keyboard |

---

## 6. Cheapest Next Experiments

In strict adherence to the project restrictions (no desoldering, no firmware writes, no arbitrary transmissions, no external power injection):

### Experiment 1: Non-Destructive DC Voltage Measurement (Cost: $0)
* **Objective:** Verify the power circuit topology and determine the exact operating VCC rail.
* **Procedure:**
  1. Insert standard AAA battery into keyboard battery compartment.
  2. With keyboard power switch ON, use a digital multimeter (DC voltage mode) to measure:
     - Voltage at battery terminals (`BAT+` to `BAT-`).
     - Voltage across the output capacitor of `U3` (boosted VCC rail).
* **Expected Outcome:** Validates whether the rail is 2.2V, 3.0V, or 3.3V.

### Experiment 2: USB Receiver Decapping & IC Inspection (Cost: $0)
* **Objective:** Identify the silicon on the reciprocal side of the wireless link.
* **Procedure:**
  1. Carefully slide or pry off the plastic shell of the original USB dongle.
  2. Inspect and photograph the IC package markings and crystal oscillator (if present).
* **Expected Outcome:** Directly reveals the receiver SoC part number, which often has published documentation where the transmitter does not.

### Experiment 3: Passive Frequency Measurement of X1 (Pending Equipment)
* **Objective:** Determine crystal X1 frequency without loading the oscillator.
* **Procedure:**
  - Place a near-field magnetic probe or high-impedance 10x oscilloscope probe near X1 while the keyboard is powered to measure the oscillation frequency without physical loading.
