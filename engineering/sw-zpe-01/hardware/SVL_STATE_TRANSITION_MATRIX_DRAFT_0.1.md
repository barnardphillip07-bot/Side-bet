# SW-ZPE-01 S_VL / Q1 / D_RET state-transition matrix — Draft 0.1

- Project baseline: SW-ZPE-01 Rev2.3
- Circuit lineage: ZPE-04A-ENC-0002 Rev0.4 (T2.2 candidate)
- Status: DERIVED ENGINEERING REQUIREMENTS / NOT OWNER-APPROVED / NOT A RELEASE SCHEMATIC
- Parent sources: preserved; this document does not alter or authenticate any DUT revision.
- Numerical limits: intentionally absent pending TEST-001 Rev1.0 and authenticated operating-envelope recovery.

## 1. Purpose and boundary

Define observable state and transition requirements for the VRECT–S_VL–L1–Q1–D_RET–D1/VSTORE candidate. This is a controller/evidence contract, not a gate-drive implementation. The ideal S_VL and behavioural Q1 in Rev0.4 are abstractions; they are not physical MOSFETs or a qualified driver.

The recovered T2.2 candidate places every declared L1 equivalent branch downstream of S_VL and defines D_RET from ground to l1_in (anode at ground, cathode at l1_in). The candidate's intended recovery path is GND → D_RET → l1_in → L1 → Rsense/SW → D1 → VSTORE/CSTORE → GND. This path remains a candidate topology, not an approved physical circuit.

## 2. State-transition evidence matrix

| State | Required commanded condition | Physical observations required | Fail-closed disposition |
|---|---|---|---|
| POWER-OFF / controller unpowered | Q1 commanded OFF; S_VL commanded open; gate networks must not depend on live logic power to maintain their defined safe bias | Both device-pin VGS values; both VDS values; driver rails; passive gate discharge; source-side and L1-side node voltages | Do not claim isolation until measured for the selected topology. No automatic restart on power return. |
| STARTUP / self-check | Keep Q1 OFF and S_VL open while supplies, sensing and interlocks are checked | Supply ramp, UVLO state, sensor plausibility, both VGS, switch leakage and fault inputs | Any missing/invalid signal holds the system in POWER-OFF. |
| ENABLE / transfer armed | Establish valid controller rails and interlocks before permitting a transfer command | Driver readiness, gate reference integrity, source envelope within approved limits | No switching if any approved limit or sensor validity is unavailable. |
| TRANSFER | S_VL and Q1 follow only the approved T2 sequence; do not infer physical gate states from logic commands | VGS per MOSFET, VDS per MOSFET, VRECT, l1_in, I(L1), I(Q1), D_RET current, D1 current, source-boundary current | Abort/hold on unexpected polarity, current discontinuity, excessive stress or invalid measurement. |
| ISOLATION REQUEST | Command S_VL open while preserving the candidate's required commutation path | Actual opening of both MOSFET channels, off-state displacement/leakage current, Coss/Cgd transients, l1_in trajectory | Do not advance on command acknowledgement alone; require device-level evidence. |
| D_RET COMMUTATION | Verify D_RET current path establishes before Q1 turn-off for every approved operating corner, consistent with the candidate test's explicit timing assertion | I(D_RET) onset and magnitude, I(L1) continuity, l1_in clamp behaviour, Q1 gate and drain waveforms | If D_RET onset or approved current margin is absent, Q1 turn-off sequencing is NOT_ACCEPTED; latch safe hold. |
| Q1 TURN-OFF | Turn Q1 off only after the approved commutation criterion is satisfied | Q1 VGS, VDS, current decay/transfer, D_RET and D1 currents, overshoot | Any missed timing, reverse current or stress excursion causes fault hold; no retry without reconciliation. |
| STORAGE TRANSFER / RECOVERY | Observe the actual D1-to-storage transfer interval; no assumption that all inductor energy reaches storage | I(D1), VSTORE, CSTORE energy change, L1 residual energy, source-boundary gross forward/reverse work and losses | Incomplete or non-closing energy ledger remains UNVERIFIED; do not label recovered energy as net generation. |
| SHUTDOWN | Stop new transfer cycles and return to the defined safe state | Both VGS, switch-node decay, stored-energy discharge path, residual voltages | Remain latched until measured safe-state criteria are met. |
| UVLO / BROWNOUT | Hardware gate bias must move to the pre-approved safe state independent of firmware timing | Each driver rail, UVLO assertion/deassertion, both VGS, Q1 and S_VL physical states | No automatic re-enable after rail recovery; require self-check and explicit re-arm. |
| SENSOR / CONTROL FAULT | Remove permission for new cycles; invoke the reviewed fault response | Sensor disagreement, stale/missing data, watchdog, command and physical-state mismatch | Latched fault; preserve last valid evidence; no autonomous retry. |
| S_VL MOSFET single-device OPEN fault | Treat pair as unavailable; inhibit transfer | Each device VGS/VDS, continuity and leakage diagnostics | Hold; no degraded-mode operation. |
| S_VL MOSFET single-device SHORT fault | Do not assume the remaining device guarantees the intended bilateral isolation in all polarities | Both device terminal states, source-to-L1 transfer in both polarities, fault-detection coverage | Hold and require independent fault containment review; no claim of bilateral isolation from one surviving device. |
| Q1 OPEN/SHORT fault | Inhibit new transfer cycles and prevent uncontrolled gate commands | Q1 VGS/VDS, current path, D_RET/D1 state, source isolation state | Hold; physical energy path and discharge safety require a fault-specific review. |
| D_RET OPEN/SHORT or reverse-recovery fault | Do not proceed with Q1 commutation | D_RET current, reverse voltage/current, L1 current continuity, Q1 VDS overshoot | Hold; no assumption that another diode path safely substitutes. |

## 3. Mandatory per-corner evidence

For every declared test corner, retain:

1. Immutable case key, source-deck hash, dependency manifest and simulator identity.
2. Both S_VL MOSFET device-pin differential VGS waveforms and VDS waveforms.
3. Driver-side supply, UVLO, fault and command-state traces.
4. I(L1), I(Q1), I(D_RET), I(D1), V(l1_in), V(sw), VRECT and VSTORE.
5. Measured D_RET onset, Q1 turn-off time and the signed timing lead between them.
6. L1 current continuity through the transition.
7. Gross source-boundary forward and reverse work, gate-drive supply work, dissipative losses and final-minus-initial stored-energy changes.
8. Complete log, native RAW output, parser-input byte identity, execution attestation and artifact hashes.
9. Result against an owner-approved numerical limit; otherwise mark BLOCKED/UNVERIFIED.

## 4. Invariants and review rules

- A logic command is not evidence of a physical switch state.
- Measure each anti-series MOSFET VGS relative to its own source at the device pins.
- All L1 parasitic/equivalent branches must remain on the intended side of the isolation boundary; confirm against the actual authenticated netlist.
- Do not count initial stored energy twice. Use consistent final-minus-initial energy changes for every storage element.
- Account for gate-driver and controller energy as external input to the measured system boundary.
- Keep analytical estimates, native simulator outputs and physical measurements in separate evidence classes.
- Every failed or missing measurement remains visible; no aggregate pass rate may conceal a failed corner.
- No hardware energisation, procurement, PCB release or fabrication authority is created by this draft.

## 5. Unresolved inputs

The following remain unresolved and must be sourced from authenticated records or explicit owner-approved engineering decisions: VRECT minimum/nominal/maximum and transients; source impedance; L1 value/tolerance/DCR/saturation/core-loss/energy envelope; Q1 and S_VL stress limits; switching frequency/duty/timing; controller supply and fault limits; D_RET commutation threshold and timing margin; energy-residual limits; thermal environment; PCB insulation/layout constraints; exact TEST-001 Rev1.0; authenticated Rev0.7 and Rev1.2 DUT bundles; and native Rev03B KiCad sources/parasitics.

## 6. Approval

This document is a derived candidate requirements artifact. It requires owner review and independent engineering review. It does not replace TEST-001, the Rev2.3 baseline, ZPE-04A-ENC-0002 history, Issue #79, Issue #90 or PR #78.
