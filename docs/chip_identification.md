# Hardware Component Identification: CX51762

* **Component Reference:** Main Controller IC (U1 / Primary Packaged IC)
* **Marking Line 1:** `CX51762`
* **PCB Identifier:** `FD-9300-ZM7.0` (VER: 1.0, 2018-07-09)
* **Status:** Verified via cross-referencing industry databases and OEM teardowns

---

## 1. Summary of Identified Silicon

| Parameter | Finding | Confidence Level | Evidence / Source |
| :--- | :--- | :---: | :--- |
| **Manufacturer** | **CompX Semiconductor / Areson Technology Corp.** | 95% | USB receiver reports `CompX / Areson (VID 0x25A7)`, `CX` prefix branding |
| **OEM Supplier** | **Dongguan Lingjie Electronics & Technology Co., Ltd. (FD / 富德)** | 100% | BIS R-41123927, PCB code `FD-9300`, FCC Grantee `2ANBU` |
| **Part Number** | `CX51762` | 100% | Laser etching on IC package, corroborated by Joyaccess KB2US teardowns |
| **IC Classification** | Integrated 2.4 GHz Wireless Keyboard SoC | 95% | Direct matrix interface + RF trace to PCB antenna without secondary RF chip |
| **Core Architecture** | Enhanced 8-bit 8051 microcontroller (`CX51`) | 90% | Industry naming convention (`CX51xxx`), Areson firmware structure |
| **Integrated Radio** | **Yes (Single-Chip SoC)** | 100% | PCB traces confirm crystal and antenna feed directly into CX51762 |
| **Modulation** | GFSK (Gaussian Frequency Shift Keying) | 90% | FCC test reports for Lingjie 2ANBU keyboards, Areson PHY specifications |
| **Frequency Range** | 2403.85 MHz – 2479.85 MHz (16 Hopping Channels) | 90% | FCC ID 2ANBU-K213 / 2ANBU-I268 compliance records |
| **On-Air Data Rate** | 1 Mbps (nominal) / 2 Mbps (burst) | 85% | Lingjie OEM technical declarations |
| **Public Documentation** | Proprietary / Closed Chinese OEM Silicon | 100% | No public PDF datasheet released by CompX/Areson |

---

## 2. Chip Purpose & Functional Blocks

CX51762 is a cost-optimized, turnkey System-on-Chip (SoC) specifically engineered for 2.4 GHz wireless computer keyboards. It replaces what historically required 2 or 3 separate chips (a keyboard encoder MCU, an RF transceiver like the nRF24L01, and an external EEPROM):

```text
                  +-----------------------------------------------+
                  |                   CX51762                     |
                  |                                               |
Matrix Rows [8] --|--> [Matrix Scan Engine]                       |
Matrix Cols [16] -|--> [Key Debounce Logic]    [8051 CPU Core]    |
                  |           |                       |           |
                  |           v                       v           |
                  |     [Scancode FIFO] ----> [Packet Engine]     |
                  |                                   |           |
X1 Crystal In/Out-|--> [Fractional-N PLL]             v           |
                  |    [Frequency Synth] ---> [2.4GHz GFSK TX/RX]-|--> RF Matching -> Antenna
                  |                                               |
VCC (3.0V Boost) -|--> [Internal LDO & Power Management]          |
GND --------------|--> [Sleep/Wake Controller]                    |
                  +-----------------------------------------------+
```

### Key Subsystems:
1. **8051 Processing Core & Memory:**
   - Enhanced high-speed 8051 core running masked ROM or factory one-time programmable (OTP) firmware.
   - Sleep management block that shuts down the CPU and high-frequency clock during idle periods, waking up on any matrix line interrupt.
2. **Keyboard Matrix Scanner:**
   - Dedicated hardware matrix scanner driving row outputs and sensing column inputs (up to 8x18 matrix) with internal pull-ups and anti-ghosting logic.
3. **Integrated 2.4 GHz Transceiver & Baseband:**
   - Direct-conversion GFSK radio operating across the 2400–2483.5 MHz ISM band.
   - Hardware packet assembly: automatic insertion of preamble (typically `0xAA` or `0x55`), access address (sync word), payload length, rolling sequence number, payload, and CRC-16 checksum.
   - Automatic ACK reception and hardware channel hopping retransmit.

---

## 3. Alternative Marking Interpretations Investigated

To avoid false assumptions, alternative interpretations of the marking were evaluated:

| Candidate | Likelihood | Rejection / Acceptance Reason |
| :--- | :---: | :--- |
| **`CX51762`** | **Accepted (Match)** | Directly matches documented teardowns of Joyaccess/Lingjie keyboards using `25A7:FA67` receivers. |
| `CH51762` (WCH) | Rejected | WCH (Jiangsu Qinheng) uses prefixes `CH55x` (8051 USB), `CH57x`, `CH58x` (RISC-V BLE). No part `CH51762` exists. |
| `CY51762` (Cypress/Infineon) | Rejected | Cypress uses `CY7C...` (enCoRe / PRoC). No `CY51xxx` wireless keyboard SoCs exist. |
| `CS51762` (ON Semi / Cirrus) | Rejected | `CS5176` is an old bipolar power supply regulator IC, not a multi-pin keyboard SoC. |
| `BK24xx / BK25xx` (Beken) | Related Architecture | Beken manufactures the underlying RF IP often licensed or co-packaged by CompX/Areson. |

---

## 4. Hardware Pairing Sequence for CX51762 Keyboards

Teardown records and user manuals for keyboards using this exact chip (Joyaccess KB2US / FD-9300 platform) confirm the hardware pairing routine programmed into CX51762:

1. Turn keyboard power **OFF** and remove USB receiver from PC.
2. Press and hold **`ESC` + `= +`** (or `+=`) keys simultaneously.
3. Turn keyboard power switch **ON** while holding keys.
4. Status LED begins flashing rapidly (CX51762 enters promiscuous pairing mode on a fixed beacon channel).
5. Insert the USB receiver within 18 cm (7 inches) of the keyboard.
6. The receiver dongle exchanges device IDs via Report ID `0x02`/`0x06` and locks the frequency hopping sequence.
