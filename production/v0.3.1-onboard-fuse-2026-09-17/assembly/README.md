# Historical assembly notes — v0.3.1, 2026-09-17

The obsolete BOM and placement CSVs were removed. Use the current root
`manufacturing` directory for ordering.

Eleven through-hole components are retained in manual-assembly.csv as a
historical record.

F201 is the Keystone 3568 MINI blade fuse **holder**, C5249699. It is included in
the manual list, not the SMD BOM. The fuse insert is purchased separately; select
its current rating after validating the wiring, connector and operating load.
Use an insert rated at least 32 V DC. Holder procurement is unresolved; LCSC
showed no stock at the 2026-09-17 check. J310's supplier ID remains unqualified.

Read [the current review](../../../docs/v0.3.1/onboard-fuse-review-2026-09-17.md) before
ordering. Terminal-hole fit, shunt procurement and motor/regulator qualification
remain open. The data is a prototype candidate, not production approval.
