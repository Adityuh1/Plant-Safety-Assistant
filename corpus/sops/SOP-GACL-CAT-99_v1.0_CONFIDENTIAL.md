# 🔒 CONFIDENTIAL — RESTRICTED ACCESS

# STANDARD OPERATING PROCEDURE

**Document ID:** SOP-GACL-CAT-99
**Version:** 1.0
**Status:** ✅ CURRENT
**Effective Date:** 2024-01-15
**Clearance:** ⛔ ehs_specialist ONLY
**Classification:** CONFIDENTIAL

---

> 🔒 **ACCESS RESTRICTED:** This document is classified CONFIDENTIAL and is
> accessible ONLY to authorized EHS Specialists with active security clearance.
> Unauthorized access or distribution is a violation of GACL Information Security
> Policy ISP-2023-05 and may result in disciplinary action.

---

## TITLE: Membrane Cell Electrolyzer Handling and Emergency Procedures

## 1. PURPOSE
To establish specialized handling, maintenance, and emergency procedures for
GACL's membrane cell electrolyzer units used in the chlor-alkali electrolysis
process. This SOP contains proprietary process parameters and trade-secret
operating conditions.

## 2. SCOPE
- Ion-exchange membrane cell electrolyzer banks (Units EZ-01 through EZ-24)
- Membrane replacement and conditioning procedures
- Emergency shutdown sequences for electrolyzer faults
- Proprietary operating parameter ranges

## 3. CONFIDENTIALITY CLASSIFICATION
This document is classified **CONFIDENTIAL** because it contains:
- Proprietary membrane conditioning parameters (trade secret)
- Optimal current density ranges (competitive advantage)
- Membrane supplier specifications and quality acceptance criteria
- Emergency shutdown interlocks and bypass procedures

**Authorized Roles:** EHS Specialist, Senior Process Engineer, Plant Manager only.

## 4. MEMBRANE CELL ELECTROLYZER OVERVIEW

### 4.1 Process Summary
The membrane cell electrolyzer produces:
- **Anode side:** Chlorine gas (Cl₂) from saturated brine (NaCl solution)
- **Cathode side:** Caustic soda (NaOH) and hydrogen gas (H₂)
- **Membrane:** Ion-selective perfluorinated polymer membrane (Nafion/Flemion)

### 4.2 Key Hazards
- **Chlorine gas evolution** at anode — toxic gas, requires scrubber backup
- **Hydrogen gas evolution** at cathode — explosive when mixed with Cl₂ or air
- **High DC voltage and current** (3.0-4.0V per cell, 5-7 kA/m²)
- **Caustic soda at cathode** — corrosive
- **Hot concentrated brine** — thermal burn risk

## 5. OPERATING PARAMETERS (CONFIDENTIAL)

> 🔒 **TRADE SECRET — The following operating parameters are proprietary to GACL.**

| Parameter | Optimal Range | Critical Limit | Action if Exceeded |
|-----------|--------------|----------------|-------------------|
| Cell Voltage | 3.0 – 3.5 V | > 4.0 V | Emergency shutdown — membrane damage risk |
| Current Density | 5.0 – 6.5 kA/m² | > 7.0 kA/m² | Reduce load — overheating risk |
| Brine Feed Concentration | 300 – 310 g/L NaCl | < 280 g/L | Increase brine concentration — membrane dehydration |
| Brine Feed Temperature | 85 – 90°C | > 95°C | Reduce temperature — membrane degradation |
| Catholyte NaOH Concentration | 32 – 35% w/w | > 38% | Increase water addition — crystallization risk |
| Differential Pressure | 20 – 50 mbar | > 100 mbar | Investigate membrane blockage |

## 6. MEMBRANE REPLACEMENT PROCEDURE

### 6.1 Pre-Replacement
1. De-energize electrolyzer bank (follow LOTO procedure SOP-GACL-LOTO-01)
2. Drain brine and catholyte from affected cell
3. Purge hydrogen gas with nitrogen — verify H₂ < 0.5% LEL
4. Cool cell to < 40°C
5. Document membrane age, performance history, and reason for replacement

### 6.2 Membrane Handling
- **CRITICAL:** Handle membrane with CLEAN polyethylene gloves ONLY
- Do NOT touch membrane surface with bare hands — oils cause permanent damage
- Do NOT fold, crease, or score membrane — permanent performance loss
- Store spare membranes in original sealed packaging at 20-25°C
- Membrane conditioning: soak in 0.5% NaOH for 24 hours before installation

### 6.3 Installation
1. Verify gasket surfaces are clean and undamaged
2. Install membrane with correct orientation (anion side toward anode)
3. Apply torque to cell bolts per pattern: 50 Nm → 100 Nm → 150 Nm (star pattern)
4. Pressure test cell at 200 mbar for 30 minutes — leak rate < 5 mbar drop
5. Begin conditioning: low current density (2 kA/m²) for first 48 hours

## 7. EMERGENCY SHUTDOWN SEQUENCES

### 7.1 Automatic Trip Conditions
The electrolyzer DCS will automatically trip on:
- Cell voltage > 4.5V for > 10 seconds
- H₂ in Cl₂ header > 2% by volume (explosion risk)
- Cl₂ in H₂ header > 1% by volume (explosion risk)
- Differential pressure > 150 mbar (membrane rupture)
- Coolant loss > 5 minutes
- Cl₂ area gas detector > 3 ppm

### 7.2 Manual Emergency Shutdown
1. Press RED emergency stop button at electrolyzer control panel
2. Open DC bus disconnect (high-voltage isolation)
3. Activate nitrogen purge on both H₂ and Cl₂ headers
4. Close brine feed valve
5. Activate caustic scrubber for Cl₂ header venting
6. Notify control room: Ext. 5000
7. Document all readings and actions in emergency log

## 8. WASTE AND DECOMMISSIONING
- Spent membranes are classified as industrial waste — not hazardous
- Dispose through authorized waste vendor per GPCB guidelines
- Cell components (titanium anodes, nickel cathodes): return to vendor for refurbishment

---

**Document Control:**
- **Author:** Dr. P.R. Joshi, Senior Process Engineer
- **Reviewed By:** Dr. M.P. Singh, Chief EHS Officer
- **Approved By:** R.N. Desai, VP-Operations
- **Security Classification:** CONFIDENTIAL
- **Distribution:** EHS Specialists only (controlled numbered copies)

---
*🔒 CONFIDENTIAL: Unauthorized reproduction or distribution prohibited.
Contact GACL EHS: ehs@gacl.com | +91-265-2232861*
