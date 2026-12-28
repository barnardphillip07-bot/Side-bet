# SW-ZPE-01 T2.3 ledger and commutation evidence reconciliation

**Date:** 2026-12-29  
**Governing baseline:** SW-ZPE-01 Rev 2.3  
**Verification authority:** TEST-001 Rev 1.0 (controlled original remains UNRETRIEVED)  
**Status:** SOURCE-RECOVERED / DERIVED CANDIDATE / STATIC REVIEW ONLY / SPICE NOT RUN / NOT RELEASED

## 1. Purpose

Record the newly recovered Rev 0.5/T2.3 engineering lineage, distinguish the corrected accounting derivative from its preserved T2.2 parent, and define the remaining execution and physical-design gates. This record does not authenticate Rev 0.7 or Rev 1.2 as approved DUTs and does not change any governing source.

## 2. Recovered source identities

The Library contains the following candidate source artifacts and package manifest:

| Artifact | Recorded SHA-256 | Evidence status |
|---|---|---|
| T2.2 full-system candidate | `d7b627860ac67d4afeff1c647c4323a747d861d50406e4f5ebaa9ce4ece228cf` | Recorded in Rev 0.5 manifest; source recovered |
| T2.2 focused testbench | `cedcb6df4cdba37bc333a491565ca062972dd7742e9f1403a509fe916b4b5b0d` | Recorded in Rev 0.5 manifest; source recovered |
| T2.3 corrected focused testbench | `a5033f3ae703634eb71f2c0875f80809d6bfcd00fbe5dfb2afafac4c4cf9b695` | Recorded in Rev 0.5 manifest; source recovered |
| T2.3 static audit script | `e7844a1c027498fc77048ba4dba1e71064315c0ac0ca405835f3575379adb1f2` | Recorded in Rev 0.5 manifest; source recovered |
| S_VL requirements register | `bbd2a7e799de4d76c7feefe351fb6510292f7cedda6e2321bb34acaf096cbd75` | Recorded in Rev 0.5 manifest; 22 requirements |
| Rev 0.5 engineering record | `61e7d0d5b58c284b00053ec2d8fadc14e4be2c350f620ab7a745bea72d0e928d` | Recorded in package manifest |

These are the SHA-256 identities recorded by the recovered package manifest/SHA256SUMS. This reconciliation inspected the recovered source text and manifest; it did not independently re-hash materialized source bytes in this run.

## 3. T2.2 energy-ledger defect and T2.3 correction

T2.2's residual expression included initial C_SVL and C_L1 stored energy on the input side while also including final-minus-initial capacitor energy changes on the output side. That is inconsistent and double-counts the initial stored energy.

For the focused fixture, C_SVL begins with 10 V across it. The duplicated term is:

`E_{C,initial}=\frac12 C_{SVL}(10\ V)^2`

| C_SVL placeholder | Duplicated initial-energy term |
|---:|---:|
| 10 pF | 0.5 nJ |
| 100 pF | 5 nJ |
| 1 nF | 50 nJ |

T2.3 corrects the residual to use a consistent final-minus-initial change for every stored-energy term:

`E_SOURCE + E_GATE_SUPPLY = ΔE_STORE + ΔE_L1 + ΔE_C_L1 + ΔE_C_SVL + ΔE_COSS + ΔE_C_GATE + E_DISS`

Initial capacitor energy remains available as a diagnostic measurement but is not added a second time. The T2.2 parent remains preserved and unchanged.

**Interpretation:** this is a valid accounting-structure correction in the source. It is not evidence that the source-current signs, behavioural-source power terms, simulator measurement expressions, or physical energy balance have been validated.

## 4. T2.3 commutation test contract

The recovered T2.3 derivative retains the T2.2 108-case sensitivity matrix and 0.5 ns maximum timestep. It adds isolation-voltage extrema and retains measurements for:

- S_VL opening and closing;
- Q1 turn-on and turn-off;
- D_RET first current onset and current at Q1 turn-off;
- L1 current at S_VL opening and Q1 turn-off;
- peak D_RET/D1 current and SW-node voltage;
- source-side gross forward/reverse work and off-state work;
- storage, inductor, capacitor, gate and dissipative energy terms.

The required physical sequence remains:

`t_{SVL,channel-block} < t_{DRET,on} < t_{Q1,channel-off}`

The source's 1 µA D_RET onset measurement is a detection definition for the candidate test, not an approved minimum commutation current. The required `I_DRET_MIN` and timing guard band remain unassigned pending controlled requirements and owner approval.

The testbench uses an ideal 10 V VRECT source and ideal/behavioural switches and diodes. It is not a PZT/bridge system simulation and does not model a selected anti-series MOSFET pair.

## 5. S_VL component requirements recovered

The Rev 0.5 register contains 22 open requirements covering bilateral blocking, bidirectional conduction, individual VDS stress, bus/transient envelope, peak/RMS/pulse current, hot RDS(on), nonlinear Qoss/Coss, Miller immunity, gate charge, per-device VGS, source-referenced drive/CMTI, leakage, body-diode recovery, SOA/avalanche, thermal capability, commutation sequencing, turn-on ordering, unpowered/UVLO fail-safe behaviour, single-device faults, PCB parasitics, boundary energy measurement and model/evidence qualification.

No requirement is promoted to closed. In particular, the 20 mΩ ideal-switch Ron and 10 pF/100 pF/1 nF capacitance sweep values remain sensitivity placeholders, not physical device specifications.

## 6. Required next execution

1. Independently materialize and hash the exact T2.2/T2.3 source bundle and all dependencies against the recovered SHA256SUMS.
2. Reconcile the T2.3 candidate test with the mandatory ZPE-05 Rev1.1 sandbox runner, preserving both parent lineages. PR #78's direct subprocess execution is not sufficient evidence of sandbox compliance.
3. Authenticate the simulator dialect and runtime/plugin closure. The public ngspice stable release is 47; the official LTspice listing currently identifies version 26.2.1. Tool availability and approved dialect must be demonstrated in the actual controlled runner, not inferred from public listings.
4. Run the 108 T2.3 sensitivity cases only in the approved sandbox, retaining exact inputs, simulator identity, full log, RAW bytes, step table, warnings and hashes.
5. Check every measurement for missing, duplicated, non-finite or ambiguous results. Confirm convergence with timestep refinement and extended ring-down; do not equate a static assertion with simulator acceptance.
6. Diagnose all 24 negative first-order commutation estimates separately. A positive gate deadtime alone does not prove D_RET current is established.
7. Replace ideal S_VL/Q1/diode placeholders only after the approved voltage/current/thermal envelope and traceable manufacturer data are recovered. Model both MOSFET device-pin VGS/VDS values, nonlinear output charge, Miller coupling, reverse recovery and extracted parasitics.
8. Complete independent review before any PCB release, procurement, fabrication or energisation.

## 7. Controlling blockers and safety boundary

- Issue #79: authenticated original Rev 0.7 and Rev 1.2 DUT bundles, dependency closures, approval records and revision-specific acceptance tables remain absent. Keep both manifests BLOCKED/NOT_RUN.
- Issue #90: approved VRECT/source-impedance envelope, L1 operating limits, switching/fault limits, diode timing/current criteria, thermal limits and PCB constraints remain unresolved.
- TEST-001 Rev 1.0 exact controlled source and native Rev03B KiCad source remain unretrieved.
- No physical component selection, PCB release, procurement, fabrication or live energisation is authorised by this candidate record.
- Inductor energy recovery is internal energy transfer. No net-positive external energy or zero-point-energy extraction result is established.

## 8. Disposition

T2.3 is the correct next candidate testbench for further ledger and commutation work; T2.2 remains its preserved parent. The energy-ledger correction is source-level evidence only. Native DUT simulation, selected-device modelling, physical measurements, independent review and system integration remain open. Do not merge or release this candidate as a qualified device.
