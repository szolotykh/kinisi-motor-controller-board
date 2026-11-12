# v0.3.1 power-layout manufacturing candidate - 2026-09-19

**Historical record only.** Its order BOM and placement CSVs were removed.
Use the current files in the root `manufacturing` directory for ordering.

The fuse is 5 mm lower, the buck group is 1.5 mm higher and the MOSFET gate route
is entirely on the front layer. This replaces the 2026-09-17 layout package.

- fabrication.zip: 11 Gerbers, separate PTH/NPTH drills and job file.
- assembly/: historical notes and manual-parts record only.
- verification/: DRC/ERC, saved-fill DRC, routing/geometry and schematic-link audits.
- manifest.json: source CAD/library and packaged-output hashes.

The supplier audit is carried forward from the prior dated sourcing check;
availability has not been rechecked for this placement-only revision. The fuse
insert rating, procurement and physical qualification remain unresolved.

J9 is now rotated 180 degrees in place, with positive left and GND right in
the component-side view. Front/back polarity markings and SWD NRST labels are updated.

C208/C209 now sit closer to U202 with direct front-layer connections. Capacitor
reference labels are positioned beside their respective parts.

See [the latest design review](../../docs/v0.3.1/layout-checkpoint-2026-09-19.md).

This package also includes the subsequent user layout edits to the power LED,
R102, 3.3V201 and R109 and the corresponding routing.
