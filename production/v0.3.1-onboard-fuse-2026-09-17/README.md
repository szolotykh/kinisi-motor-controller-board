# v0.3.1 on-board fuse manufacturing candidate — 2026-09-17

Current saved design: PCB-mounted Keystone 3568 MINI fuse holder F201 and
LM74500-Q1 / CSD18540Q5B reverse-polarity protection. This package supersedes the
2026-09-16 external-fuse candidate.

- fabrication.zip: 11 Gerbers, separate plated/non-plated drill files and job file.
- assembly/: 71 SMD positions / 40 BOM groups, 11 manual parts, 89 full positions.
- verification/: zero-error/warning DRC and ERC, saved-fill DRC and routing audit.
- manifest.json: hashes of source CAD/library files and all packaged outputs.

F201 is a holder in the manual-assembly list; buy and fit the fuse insert separately.
Fuse amperage and holder sourcing remain unresolved. LCSC listed C5249699 with no
stock at the check. Hardware thermal/electrical and inherited component
qualifications also remain open; this is not a production-approved design.

See [the design review](../../docs/v0.3.1/onboard-fuse-review-2026-09-17.md).
