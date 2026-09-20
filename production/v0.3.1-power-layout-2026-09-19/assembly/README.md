# Assembly files — v0.3.1, 2026-09-19

The SMD BOM and SMD-pos files contain the same 71 top-side references (40 BOM
groups). The all-pos file includes all 89 footprints and is reference only.
Eleven through-hole components are listed separately in manual-assembly.csv.

F201 is the Keystone 3568 MINI blade fuse **holder**, C5249699. It is included in
the manual list, not the SMD BOM. The fuse insert is purchased separately; select
its current rating after validating the wiring, connector and operating load.
Use an insert rated at least 32 V DC. Holder procurement is unresolved; LCSC
showed no stock at the 2026-09-19 check. J310's supplier ID remains unqualified.

Read [the current review](../../../docs/v0.3.1/power-layout-review-2026-09-19.md) before
ordering. Terminal-hole fit, shunt procurement and motor/regulator qualification
remain open. The data is a prototype candidate, not production approval.
