# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

KiCad 9 hardware design for the **Kinisi smart motor controller board** — an STM32F405-based board driving 4 brushed DC motors with quadrature encoder feedback (USB serial, I2C, CAN, GPIO). This repo is **design data only**: there is no firmware, build system, or test suite here.

Companion repos (all under https://github.com/szolotykh):
- Firmware: https://github.com/szolotykh/kinisi-motor-controller-firmware
- Client libraries: https://github.com/szolotykh/pykinisi, https://github.com/szolotykh/ArduinoKinisi, https://github.com/szolotykh/jskinisi
- ROS integration: https://github.com/szolotykh/kinisiros

## Editing design files

- `smart_motor_controller.kicad_pcb` (~46k lines) and `.kicad_sch` are large machine-managed S-expression files. **Edit them in KiCad, not by hand** — manual text edits risk silent corruption. Only hand-edit for trivial, well-understood metadata changes.
- The schematic is hierarchical: top sheet plus `power.kicad_sch` (TPS54331 5–12V→3.3V) and `brushed_motors_and_encoders.kicad_sch`.
- 4-layer board (F_Cu / In1_Cu / In2_Cu / B_Cu). SMD parts standardized on 0603.
- `*.lck` files mean KiCad has the project open; ignore them and don't commit them.
- Legacy `.sch`/`.lib`/`-rescue.kicad_sym` files are migration leftovers — prefer the `.kicad_*` files.

## Fabrication workflow (JLCPCB)

Production targets JLCPCB. When finalizing a revision, regenerate and commit production data together:
- All current manufacturing files → `manufacturing/`: Gerbers, drills, `kinisi.zip`,
  the SMD BOM (with LCSC part numbers), and the SMD position CSV.

Regenerate the complete manufacturing package with `python manufacturing/generate.py`.
It checks DRC/ERC, builds the SMD BOM from the saved schematic, validates it
against the PCB, and publishes the Gerbers, drills, ZIP and placement CSV together.
For placement-only refreshes use `python manufacturing/export_placement.py`.
It applies the component `FT Rotation Offset` and `FT Position Offset` fields to a fresh KiCad SMD
export. Do not overwrite it with a raw KiCad position export or rotate routed
footprints to correct JLCPCB's model orientation. Store future corrections in
schematic and PCB fields, and mirror them into the local footprint library.
Position offsets are comma-separated x,y millimetres in footprint-local axes;
the exporter transforms them using the raw PCB rotation. Its origin is the
footprint anchor (`FT Origin=Anchor`), and offsets never move the routed pads.

The BOM's LCSC part column feeds JLCPCB assembly — keep it populated. The current
design requires KiCad CLI 10 or newer. The generator detects the per-user KiCad
installation, or accepts an explicit `--kicad-cli` path.

## Revisions & git

- Each board revision gets its own `vX.Y` branch (e.g. `v0.3`, `v0.4`), merged into `main` via PR.
- Reference designators: `M0`–`M3` motor outputs, `ENCODER_0..3_A/B` encoder signals, `U2` main MCU, `U201` power converter, `J*` connectors.
