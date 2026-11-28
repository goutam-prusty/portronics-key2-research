# Finding: Regulatory Records & OEM Identification (POR-372)

* **Target Device:** Portronics Key2 Combo (Model: POR 372 / Batch: 1119)
* **Regulatory Marking:** BIS R-41123927
* **Date:** 2026-11-27
* **Status:** Verified

---

## 1. BIS Certification Analysis

The regulatory number `R-41123927` corresponds to the **Bureau of Indian Standards (BIS) Compulsory Registration Scheme (CRS)** for electronic IT products imported into or sold in India.

* **License Holder / Marketer:** Portronics Digital Pvt. Ltd.
* **Registered OEM Manufacturer:** **Dongguan Lingjie Electronics & Technology Co., Ltd.**
  * *Location:* Lingjie Industrial Park, Dongguan, Guangdong Province, China.
  * *Business Profile:* Major OEM/ODM supplier specializing in 2.4 GHz wireless keyboards, mice, and office peripherals for international brands.

---

## 2. OEM Regulatory Cross-Referencing (FCC Database)

Dongguan Lingjie holds the United States FCC Grantee Code: **`2ANBU`**.

Cross-referencing technical filings under grantee code `2ANBU` for equivalent 2.4G wireless keyboards (e.g. `2ANBU-K213`, `2ANBU-K212`, `2ANBU-K810`) provides verified laboratory test reports:

| Regulatory Parameter | Reported Value | Source |
| :--- | :--- | :--- |
| **Operating Frequency Range** | 2403.85 MHz – 2479.85 MHz | FCC Test Reports (2ANBU-K213) |
| **Modulation Scheme** | GFSK (Gaussian Frequency Shift Keying) | FCC Test Reports (2ANBU-K213) |
| **Channel Count** | 16 discrete channels | FCC Operational Description |
| **Antenna Type** | PCB trace antenna (integrated) | FCC Internal Photos |
| **Channel Hopping** | Automatic frequency hopping / adaptive channel selection | FCC Operational Description |

---

## 3. Engineering Conclusions

1. **Portronics POR 372 is a localized rebrand** of a Dongguan Lingjie reference wireless combo platform.
2. The RF characteristics match standard consumer 2.4 GHz GFSK systems operating on the 2403.85–2479.85 MHz band.
3. The specific frequency offset (`.85 MHz`, e.g. 2403.85 MHz) is a hallmark of Beken Corporation / Areson transceivers derived from specific crystal reference frequencies (e.g. 12 MHz or 16 MHz reference with fractional-N PLL divisors).
