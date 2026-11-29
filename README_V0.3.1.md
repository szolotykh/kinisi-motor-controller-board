# Kinisi Motor Controller - v0.3.1

## J101 expansion header on the private-FRAM layout

Viewed from the component side with J101 at the top edge, the rightmost four
pins form the 3.3 V UART connection. TX and RX are named from the Kinisi
controller's perspective. Connect Kinisi TX to the host's RX, Kinisi RX to the
host's TX, and join the grounds.

| Row, from left to right | Left end | GPIO 0/1 | GPIO 2/3 | GPIO 4/5 | CAN | UART | Right end |
|---|---|---|---|---|---|---|---|
| Nearest board edge | 13 GND | 11 GPIO 0 | 9 GPIO 2 | 7 GPIO 4 | 5 TX | 3 TX | 1 GND |
| Toward MCU | 14 3.3 V | 12 GPIO 1 | 10 GPIO 3 | 8 GPIO 5 | 6 RX | 4 RX | 2 3.3 V |

Earlier v0.3.1 layouts put UART on pins 5/6 and CAN on 3/4. Check cable
pin assignments when moving between layouts. CAN2_TX and CAN2_RX are
MCU-side transceiver signals. J102 continues to carry the external I²C2 bus.

The component side labels GPIO channels 0–5 by number. The CAN and UART
columns show TX on the board-edge row and RX on the inner row, with each
interface name on the third row. The back numbers all ten signal pins 0–9.
Both sides mark GND and 3.3V at each end of J101.
Channels 6/7 share the CAN TX/RX pins and channels 8/9 share the UART TX/RX
pins. Use firmware built for this private-FRAM layout. Earlier v0.3.1 firmware
uses a different channel order and exposes the onboard memory bus on channels
8/9. UART command transport also requires firmware support.

## Current status - fixed current limit, 2026-11-17

Each driver now uses a 0.1 ohm, 0.5 W Panasonic 0805 shunt (C2074770) and
1.2 kohm / 1 kohm 0402 VREF divider, targeting approximately 1.5 A nominal
current regulation. See [current-limit selection and layout](docs/v0.3.1/current-limit.md)
and the [current manufacturing package](manufacturing/README.md).
The three resistor types were listed in stock; order allocation and physical
thermal qualification remain pending.

## Historical power-area checkpoint, 2026-09-19

The MOSFET gate connection now stays entirely on the front layer, removing the
trace and two vias that crossed the back-layer VMOTORS region. F201 moved down
5 mm, the buck group moved up 1.5 mm, and Q201 moved up 2.5 mm. The power LED
remains beside the converter. Local controller/capacitor placement and supply
routing were adjusted; original footprints, shunts, connectors and inner planes
are preserved.

J9 is rotated 180 degrees: positive is left toward the fuse, ground right in
the component-side view. The hole locations are unchanged. SWD pin 4 now has
NRST labels on both sides. C208/C209 are closer to U202 with shorter front-layer
connections, and the power-area capacitor references now sit beside the correct parts.

Full DRC/ERC reports zero violations, zero unconnected items and zero schematic
parity issues. All 89 schematic links match and native pad/drill geometry is
unchanged. This checkpoint includes the latest user layout edits following `6f51f28`.

This remains a prototype candidate. Fuse amperage, procurement, enclosure fit,
effective C208 capacitance and electrical/thermal qualification remain open.
Existing shunt, connector and inductor qualifications also remain open.

- [Current review and images](docs/v0.3.1/layout-checkpoint-2026-09-19.md)
- [Manufacturing candidate](production/v0.3.1-power-layout-2026-09-19/README.md)
- [Fabrication ZIP](production/v0.3.1-power-layout-2026-09-19/fabrication.zip)

## Historical implementation and validation notes

The following notes preserve earlier implementation details, including the motor
timer table. Dated findings/status statements below are historical; use the
current review linked above for the present state.

## Implemented changes

J104 SWD now includes **+3V3 on pin 5** using a five-pin 2.54 mm header.
Pins 1–4 remain GND, SWCLK, SWDIO, NRST. Pin 5 connects directly to the
+3V3 inner plane. The current header origin (pin 1) is (145.19, 57.45) mm.
Post-change configured DRC/ERC and parity remain clean; the final review
records the outstanding supply-label alignment issue.

| References | Final selection | Source |
|---|---|---|
| J10 | GCT USB4105-GF-A-120, LCSC C5184243 | USB4105 symbol and footprint; 1.20 mm shell-stake variant |
| U2 | ST STM32F405RGT6TR, LCSC C2054141 | Same STM32F405RGT6 device and LQFP64 package; tape-and-reel ordering suffix |
| C302, C304, C306, C308 | FOLLON EFVM035ADA470M0554, 47 ÂµF / 35 V, LCSC C22387982 | Exact V4 CP_Elec_5x5.4 footprint; positive pad 1 to VMOTORS |
| R105, R106 | Independent 5.1 kÎ© CC1/CC2 pulldowns, 0603 | V4 circuit |
| R107, R108 | 4.7 kÎ© top / 10 kÎ© bottom VBUS divider, 0603 | V4 circuit |
| R109 | 10 kÎ© PB2/BOOT1 pulldown, 0603 | Added for deterministic system-memory boot selection |

J10 faces out through the existing left board edge. USBLC6-2SC6 protection U3 and 15 Î© series resistors R103/R104 are retained. The capacitor replacements required moving nearby ceramic capacitors and rerouting their short power connections. All components, including R105-R109, are on the top side. There are no bottom-side components.

## MCU and firmware assignments

### All motor PWM channels — v0.3.1

Motor names in this table follow the schematic labels.

| Motor | OUT1 pin / timer channel | OUT2 pin / timer channel | Firmware index |
|---|---|---|---|
| M0 | PB14 — TIM12 CH1 | PB15 — TIM12 CH2 | 0 |
| M1 | PC8 — TIM8 CH3 | PC9 — TIM8 CH4 | 2 |
| M2 | PC6 — TIM8 CH1 | PC7 — TIM8 CH2 | 1 |
| M3 | PA8 — TIM1 CH1 | PA10 — TIM1 CH3 | 3 |

**The existing firmware indexes M1 and M2 in the opposite order to the schematic
labels.** This mismatch predates v0.3.1 and is preserved in this revision.

On original V3, M3 OUT2 uses **PA9 / TIM1 CH2**. In v0.3.1, it moves to
**PA10 / TIM1 CH3**, and PA9 is reserved for USB sensing.

### Changes from original V3

| Function | Original V3 | v0.3.1 |
|---|---|---|
| M3_OUT1 | PA8, U2 pad 41, TIM1 CH1 AF1 | Unchanged |
| M3_OUT2 | PA9, U2 pad 42, TIM1 CH2 AF1 | PA10, U2 pad 43, TIM1 CH3 AF1 |
| USB_SENSE | Unconnected | PA9, U2 pad 42 |
| BOOT1 | PB2, U2 pad 28, unconnected | PB2 with 10 kÎ© pulldown |
| USB Dâˆ’ / D+ | PA11 / PA12 | Unchanged |

The companion firmware adds `MP_V3_1` and PlatformIO environment `genericSTM32F405RG_v0_3_1`. Original V3 remains the default `genericSTM32F405RG` environment, with PA9 motor PWM and application VBUS sensing disabled. v0.3.1 enables application VBUS sensing and configures PA9 as an input without pulls. PA10 remains a motor timer pin; application USB does not initialize it as USB ID.

The motor initialization, PWM start, direction, coast and brake paths use the configured channels; the CCR writer already supports channel 3. Existing user PWM-frequency edits in hw_motor.c/h were retained. Both firmware configurations build successfully; see [build log](docs/v0.3.1/firmware-build.log). No firmware has been flashed during this work.

## Electrical and ROM boot review

The STM32F405RGT6 is LQFP64. PA10 supports TIM1 CH3 AF1. ST AN2606's STM32F40xxx/41xxx section describes USB FS forced-device boot; PA10 is also a USART1 RX bootloader input without a pull. USB ID is not needed for this forced-device use. The existing 16 MHz HSE meets the documented integer-MHz 4â€“26 MHz range. BOOT0 high and BOOT1 low select system memory. These conclusions are based on the [STM32F405 datasheet](https://www.st.com/resource/en/datasheet/stm32f405rg.pdf) and [AN2606](https://www.st.com/resource/en/application_note/an2606-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf), including ROM-version differences; verify the actual silicon on hardware.

The divider produces 3.40 V nominal at 5 V VBUS. With 1% resistors, 5.25 V VBUS gives approximately 3.59 V worst case, below the 4 V unpowered limit discussed in [AN4879](https://www.st.com/resource/en/application_note/DM00296349-.pdf). At 4.4 V VBUS, the low tolerance extreme is approximately 2.974 V, above 0.7 Ã— 3.6 V. The 4.7 kÎ© / 10 kÎ© values also follow ST's [F2/F4 VBUS sensing guidance](https://community.st.com/stm32-mcus-60/management-of-vbus-sensing-for-usb-device-design-93). Fit 1% parts; powered/unpowered leakage and attach/detach still require measurement.

The installed drivers are DRV8870DDA, not V4's DRV8873. Their typical 100 kÎ© input pulldowns hold undriven inputs low; both inputs low select sleep/coast after the sleep delay. This supports the PA10 assignment during reset/ROM operation, but is not a measured motor-safety guarantee. Newer ROM versions also probe other interfaces, including I2C3 on PA8. Disconnect external interface traffic and motors during initial DFU testing. See [TI DRV8870 datasheet](https://www.ti.com/lit/ds/symlink/drv8870.pdf).

The 35 V bulk rating matches the requested V4 part. Check regenerative and supply transients against that rating across the marked 6.5â€“28 V operating range before release.

## Verification results â€” 2026-09-09, KiCad 10.0.6

- Connectivity audit: PASS, 347 PCB pads checked against the exported schematic. Existing nodes unchanged except J10 replacement and U2 pads 28/42/43. Capacitor polarity and exact V4 pad geometry verified. [Audit](docs/v0.3.1/connectivity-audit.json).
- Refilled PCB DRC: **0 unconnected items**; 88 rule findings. Baseline: 82. No added shorts, copper-clearance violations, courtyard overlaps, or silkscreen-over-copper collisions.
- Four added hole-clearance findings are intrinsic to the exact USB4105 footprint: approximately 0.1944 mm versus the project's 0.25 mm rule. Obtain manufacturer/fabricator acceptance or resolve the footprint requirement before ordering; no global rule was relaxed.
- Other DRC findings: 65 library geometry mismatches (baseline 63), six inherited drill-size findings, six inherited dangling tracks, five inherited nonmirrored bottom texts, one inherited copper-clearance warning, and one inherited library issue. The six small thermal drills need fabrication review.
- ERC: 42 findings versus baseline 43. These are not a clean ERC result; inherited power-driver, symbol-library and other findings remain in the report.
- Schematic/PCB parity: 67 metadata findings versus baseline 72. Electrical connectivity is checked independently above; unchanged-component metadata has not been broadly rewritten.
- Actual rendered top/bottom PCB and affected schematic images were inspected. Connector board-edge orientation, capacitor polarity/placement, new bottom resistor placement and revised annotations were reviewed. 3D models are a visual check, not mechanical qualification.

Reports: [DRC](docs/v0.3.1/revision-drc.json), [ERC](docs/v0.3.1/revision-erc.json), [top render](docs/v0.3.1/final-3d-top.png), [bottom render](docs/v0.3.1/final-3d-bottom.png), [schematics](docs/v0.3.1/schematic/).

## Historical top-side and plane review — 2026-09-09

All components are on the top side. Routing uses F.Cu and B.Cu only.
In1.Cu is reserved for +3V3 and In2.Cu for GND; the final board has **zero
inner-layer track segments**. Both inner planes were refilled and inspected.

There are 23 added vias, reduced from 30: four join duplicated USB-C data
contacts, six form three +5V bridges across existing outer routing, four form
two USB_SENSE bridges, and nine connect local ground copper to the GND plane.
BOOT1 is routed on top without added vias. Ground stitches serve U3, R105,
three relocated ceramic ground pads and four bulk capacitors. Each via's
position and purpose is recorded in the
[layer/via review](docs/v0.3.1/layer-via-review.json).

All added vias pass the [pad audit](docs/v0.3.1/via-pad-audit.json), with
at least 0.22 mm copper-edge separation from SMD lands. Original thermal-pad
vias are outside this added-via audit.

Final checks: zero unconnected items; the same 88 documented DRC findings;
347 mapped PCB pads pass connectivity checks; no bottom components; correct
inner-plane nets; no inner routing; no added via-in-pad overlaps. The final
top/bottom renders, outer copper, USB detail and both planes were visually
reviewed. Fabrication remains on hold for the previously documented issues
and outstanding hardware validation.

## Hardware validation and release checklist

1. Resolve or formally accept the listed ERC/DRC and library discrepancies. Confirm USB4105 alignment-hole clearance with its land pattern and the chosen fabricator; validate enclosure/cable clearance and capacitor height. Inspect inherited bottom motor labels (M4/M3/M1/M0) against top labels and the existing firmware motor ordering before relying on them.
2. On assembled hardware, inspect capacitor polarity, measure rail-to-ground resistance, and power with current limiting. Confirm PA9 sensing voltage with USB present/absent and main power present/absent; check back-power behavior.
3. With motors disconnected and external UART/CAN/I2C/encoder traffic isolated, connect a USB data cable. Hold BOOT0, press/release NRST while BOOT0 remains high, then release BOOT0. R109 holds BOOT1 low. Verify STM32 ROM DFU enumeration on the actual MCU revision.
4. Program and verify the v0.3.1 application image at its linked flash address (normally 0x08000000), using the host's STM32 DFU programming tool. Release BOOT0 and reset to return to application boot. Check application USB enumeration and repeated attach/detach. This procedure has not yet been tested on hardware.
5. Scope PA8/PA10 through reset and ROM programming before connecting motors. Verify M3 PWM frequency, duty, direction, coast and brake, then all other motors and encoders. Confirm no unintended output during reset, bootloader entry or USB activity.
6. Check motor-rail ripple and regenerative transients against the 35 V capacitor rating. Validate USB signal quality/robustness; the short connector fanout changes include layer transitions and have not undergone impedance simulation or USB compliance testing.
7. After acceptance, regenerate the complete BOM, placement, Gerber and drill outputs from this revision and review them together. No production files have been regenerated or published while release is on hold.

The original work plan is fulfilled for implementation and software/design checks; physical programming, motor tests and manufacturing release remain open. Migration scripts and baseline reports are retained under docs/v0.3.1 for review, not as a substitute for the final KiCad files.

## Historical commit snapshot — 7ba2423

The current KiCad project settings use 0.18 mm minimum hole clearance and
hole-to-hole clearance, and a 0.20 mm minimum through-hole drill diameter.
These working-copy settings are preserved in this commit. The earlier
88-finding report used the original 0.25/0.25/0.30 mm limits and is retained
as historical review evidence.

The refreshed [commit DRC](docs/v0.3.1/commit-drc.json) has 77 rule findings, 0 unconnected items and 0 metadata parity findings. Changing these limits does not establish fabricator acceptance; manufacturing release and hardware validation remain pending.
