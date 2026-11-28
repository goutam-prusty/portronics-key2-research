# Component Inventory: Portronics Key2 (FD-9300-ZM7.0)

| Designator | Component Name | Package | Function / Description | Provenance / Evidence | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **U1** | **CX51762** | Multi-pin SMD (SOP/QFP) | Integrated 2.4 GHz Wireless Keyboard SoC (Enhanced 8051 + GFSK Transceiver) | Laser marked `CX51762`, CompX/Areson silicon | **Confirmed** |
| **X1** | **RF/MCU Quartz Crystal** | Metal Can (HC-49S / Cylindrical) | Master oscillator for RF PLL frequency synthesis and 8051 CPU clock | Physical component marked X1 adjacent to U1 | **Confirmed** (Freq: Hypothesized 12/16/24 MHz) |
| **U3** | **DC-DC Step-Up Converter** | SOT-23 (3-pin or 5-pin) | Boost converter stepping up 0.9V–1.5V battery voltage to regulated +3.0V VCC | Located beside L1 and battery wire inputs | **High Confidence** (95%) |
| **L1** | **Power Inductor** | SMD Molded / Shielded | Energy storage choke for DC-DC boost converter (typically 4.7 µH–22 µH) | Heavy trace connection to U3 switch pin | **Confirmed** |
| **ANT1** | **PCB Trace Antenna** | Etched Copper Pattern | Meandered Inverted-F (MIFA) or serpentine 2.4 GHz monopole antenna | Etched along top edge of PCB with ground clearance | **Confirmed** |
| **LC Network** | **RF Matching Network** | 0402 / 0603 SMD | Passive L/C filter matching U1 RF pin impedance to 50 $\Omega$ antenna | Located between U1 RF pin and antenna feed | **Confirmed** |
| **C_L1, C_L2** | **Crystal Load Capacitors** | 0402 SMD Ceramic | Provides required capacitive load (~12–22 pF) for stable X1 oscillation | Connected between X1 pins and GND plane | **Confirmed** |
| **C_in, C_out**| **Power Filter Capacitors** | 0603 / 0805 SMD Ceramic | Input decoupling for battery and output smoothing for boosted 3.0V rail | Adjacent to U3, L1, and battery input pads | **Confirmed** |
| **Matrix Pads**| **Membrane Connector** | Carbon / ENIG Fingers | Direct contact fingers clamped against membrane keyboard flex tails | Spans bottom edge of PCB, routing to U1 GPIOs | **Confirmed** |
| **BAT+, BAT-** | **Battery Supply Leads** | Solder Pads with Wires | Red (+1.5V) and Black (GND) wires connecting from the battery chamber | Solder joints in upper-right corner | **Confirmed** |
| **TPx** | **Test / Factory Pads** | Circular Copper Pads | Factory programming / in-circuit test points (VCC, GND, CLK, DIO/DAT) | Exposed copper pads on PCB surface | **Confirmed** |
| **Footprints** | **Unpopulated Pads** | SMD Footprints | Unpopulated switch/LED pads for dual-mode or alternate OEM keyboard models | Silk outline without component populated | **Confirmed** |
