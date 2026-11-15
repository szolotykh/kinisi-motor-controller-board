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

`R_Shunt_ROHM_LTR10L_0508` is the ROHM LTR10L wide-terminal land pattern:
0.74 x 2.20 mm pads, 0.50 mm gap. See the
[selection and source drawings](../docs/v0.3.1/current-limit-0508.md).
