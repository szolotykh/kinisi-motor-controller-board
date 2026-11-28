# Project-local land patterns

These footprints preserve the board's existing customized land patterns,
including the requested V4 USB-C and bulk-capacitor geometry. Each name is
prefixed by its component reference because existing instances differ from
standard library geometry. The schematic and PCB use the same assignments.

The library makes those customizations explicit and available on another
machine. DRC library comparison remains enabled; future geometry edits
should be reviewed and saved to the corresponding project footprint.
This snapshot does not itself certify a manufacturer's recommended land
pattern or fabrication capability.

`R_Shunt_Panasonic_ERJ6D_0805` is the active 0.1 ohm shunt land pattern:
1.10 x 1.40 mm pads, 1.00 mm gap, 3.20 mm span, following Panasonic's general
0805 land recommendations. `R_VREF_0402_1005Metric` stores the standard KiCad
0402 geometry locally for the active VREF divider resistors. The preceding
`R_VREF_0603_1608Metric` footprint is retained for earlier checkpoints. See the
[selection and source drawings](../docs/v0.3.1/current-limit.md).

`R_Shunt_ROHM_LTR10L_0508` is retained for the preceding checkpoint; it is not
used by the current BOM.
