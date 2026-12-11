# v0.3.1 review evidence

Latest: [final board review](final-review/README.md) records current configured
and expanded check results, component-rating findings, and the reviewed source
hash. Fabrication remains on hold. New generated reports, renders and temporary
audit scripts are retained locally and excluded from the board commit.

The evidence and migration scripts listed below describe the earlier revision
state, before the local-library cleanup and five-pin SWD header addition.

See ../../README_V0.3.1.md for release status, findings and hardware tests.
The final KiCad files at the repository root are authoritative. SHA-256
fingerprints are in design-sha256.json. No production package is released.

Final evidence: revision-{netlist.xml,erc.json,drc.json}, connectivity-audit.json,
firmware-build.log, final-3d-{top,bottom}.png, routed-{top,bottom}.{svg,png},
and schematic/. Baseline reports and PCB/project snapshots support comparison.

Run audit_connectivity.py with KiCad 10's bundled Python after exporting the
current XML netlist and running DRC with zone refill and schematic parity.
It verifies unchanged nodes, expected assignments, all mapped PCB pads,
capacitor polarity, and V4 pad geometry. The sibling V4 repository is required
for the geometry comparison.

The migration/route scripts are retained as implementation records. They are
not a general regeneration command: migrate_schematic.py is a one-time edit,
and migrate_pcb.py + route_pcb.py rebuild placement/copper from the baseline,
overwriting subsequent annotation edits. KiCad's save operation may reset the
project rules when loading a snapshot; preserve/restore the original project
before generating authoritative DRC. Use the checked-in final design for review.

The render images were actually inspected. A 3D preview cannot establish
fabricator acceptance, enclosure fit, electrical margins or hardware behavior.
