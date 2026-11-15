# Fixed current limit with 0508 shunts

R301-R304 use ROHM **LTR10LEZPFLR220**, **C28129073**, 0.22 ohm,
1 W, 1%, in a 0508 wide-terminal package. VREF remains connected to +3V3.
This replaces the 0.10 ohm, 1.5 W LTR18 parts in the preceding CAD revision.

The DRV8870 nominal threshold is `VREF / (10 * RISEN)`:

- At 3.3 V VREF: 1.50 A.
- At the regulator's calculated 3.224 V setpoint: approximately 1.466 A.
- At 1.5 A RMS through the shunt: approximately 0.495 W dissipation.

This is a nominal current-regulation setting, not a guaranteed maximum or a
qualified continuous board rating. Reference, driver and resistor tolerances
affect the threshold. Validate temperatures and current on the populated board;
the 1 W rating depends on the manufacturer's thermal conditions and derating.

## Layout

The custom `Kinisi_Board:R_Shunt_ROHM_LTR10L_0508` footprint follows ROHM's
recommended land pattern: two 0.74 x 2.20 mm pads, 0.50 mm inner gap,
1.98 mm total span. The body is 1.25 x 2.00 mm. Its copper bounding area is
4.356 mm2 versus 9.312 mm2 for the preceding LTR18 footprint.

The four shunt anchors, driver positions, VREF connections and motor-output
zones are preserved. The straight front-layer ISEN/GND stubs terminate at the
new pad centers; zones are refilled. No vias were added or placed in the pads.
The 3D preview uses the existing generic wide-terminal model scaled to the
new body dimensions; it is not a manufacturer mechanical model.

## Procurement

JLCPCB listed **9 pieces** on 2026-11-12. Five boards require **20 pieces**
before any assembly allowance. The user selected this part with procurement
pending; the generated BOM does not imply sufficient inventory or order readiness.

## Verification

KiCad 10.0.6 DRC, ERC and schematic parity pass with the pre-existing check
exclusions unchanged. All seven manufacturing-export tests pass. Exported
top-copper, footprint/courtyard and schematic images were visually inspected.
The geometry audit confirms unchanged footprint anchors, angles, layers,
identities and pad nets; unchanged pads outside R301-R304; no added/removed
tracks or changed vias; and exactly 16 adjusted local front-layer trace stubs.
The regenerated package contains 40 BOM groups and 71 SMD placements, with
all four shunts mapped to C28129073. JLCPCB placement-preview verification and
physical electrical/thermal testing are still required.

## Sources

- [ROHM LTR/LTRL specifications](https://fscdn.rohm.com/en/products/databook/datasheet/passive/resistor/chip_resistor/ltr-low-e.pdf)
- [ROHM land patterns, page 4](https://fscdn.rohm.com/en/techdata_basic/resistor/soldering_condition/soldering_condition_resistors_an-j.pdf)
- [TI DRV8870](https://www.ti.com/lit/ds/symlink/drv8870.pdf)
- [JLCPCB C28129073](https://jlcpcb.com/partdetail/ROHMSemicon-LTR10LEZPFLR220/C28129073)
