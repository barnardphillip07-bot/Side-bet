# DINGOOS-SUPPLY-CHAIN-ASSURANCE-001 — CI SBOM, dependency audit and provenance

**Revision:** 0.1.0  
**Status:** IMPLEMENTED IN FEATURE BRANCH / CI VERIFIED ON EXACT HEAD / INDEPENDENT REVIEW PENDING  
**Parent:** [#93 DingoOS Platform Capability Integration](https://github.com/barnardphillip07-bot/Side-bet/issues/93)  
**Stacked on:** [PR #96 OpenTelemetry toolchain tracing](https://github.com/barnardphillip07-bot/Side-bet/pull/96), [PR #94 FMI 3.0.2 adapter](https://github.com/barnardphillip07-bot/Side-bet/pull/94).

## 1. Purpose

Add an initial operational software-supply-chain control to the existing EIS-002 CI workflow:

- generate a reproducible CycloneDX 1.7 SBOM for the installed Python CI/test environment;
- audit installed Python packages against public vulnerability advisories;
- generate signed GitHub artifact provenance for the SBOM file;
- verify the attestation with GitHub CLI;
- retain SBOM and audit outputs as bounded CI artifacts;
- pin the GitHub Actions used by this workflow to immutable commit SHAs.

This extends the existing Security Core and DingoOS Engineering Standard; it does not create a new security control plane.

## 2. Implemented controls

| Control | Implementation |
|---|---|
| Python CI-environment inventory | CycloneDX Python `cyclonedx-bom==7.6.0`, spec 1.7, reproducible output |
| Package vulnerability audit | PyPA `pip-audit==2.10.1`, local installed environment, fail on known findings |
| SBOM provenance | GitHub `actions/attest` v4.2.2 pinned to commit `1e69f48acb82d1966a394da916b4c1698aa569d6` |
| Attestation verification | `gh attestation verify` against the repository |
| Action pinning | checkout, setup-python, upload-artifact and attest actions pinned to full commit SHAs |
| Permissions | `contents: read`, `id-token: write`, `attestations: write`; no repository write token or artifact-metadata write |
| Artifact retention | SBOM and audit report uploaded with 30-day retention |

## 3. Exact evidence scope and limitations

The generated SBOM describes the installed **Python CI/test environment**, including pinned development, FMI, telemetry and supply-chain tooling and resolved installed packages.

It is **not** a complete SBOM for a production DingoOS application or deployed service because the authoritative production runtime/package manifest and release artifact are not yet established in this work package. It does not inventory the GitHub-hosted runner's complete operating system, external actions' runtime dependencies, native system libraries or every external executable.

The `pip-audit` step checks installed Python package versions against its advisory sources. It is not static code analysis, malware detection, a complete OS/native-library scanner or a guarantee that dependencies are safe. A clean result means no known Python package vulnerabilities were reported by the selected advisory service at the time of the run.

The signed attestation proves provenance for the generated SBOM file in the GitHub workflow. It is **not** a SLSA Level claim or provenance attestation for a production DingoOS binary, container or deployment.

No vulnerabilities are silently ignored. If a finding occurs, the CI gate fails; remediation or a separately documented, time-limited risk disposition is required. No blanket allowlist is created by this work package.

## 4. Security and privacy boundaries

- The workflow uses a public repository and public package sources.
- The attestation action receives only the minimum GitHub token permissions required for OIDC attestation.
- Checkout does not persist credentials.
- No production secrets or customer data are supplied to dependency tools.
- SBOM and audit artifacts are retained for 30 days; they are CI evidence, not the canonical Knowledge Snowflake record.
- Accepted evidence may be admitted to Knowledge Snowflake only through existing source, approval and provenance controls.

## 5. Next production-grade steps

1. Establish authoritative runtime dependency manifests and package/build outputs for DingoOS services.
2. Generate per-component production SBOMs and an assembled product SBOM.
3. Generate and verify SLSA provenance for actual release artifacts, not just CI metadata.
4. Sign release artifacts and verify signatures before deployment.
5. Add native-library/container/OS scanning, secret scanning, license policy and vulnerability triage.
6. Connect SBOM, attestation and audit evidence to the existing Snowflake object/version record and release approval.

## 6. References

- CycloneDX Python: https://github.com/CycloneDX/cyclonedx-python
- CycloneDX 1.7 specification: https://cyclonedx.org/specification/overview/
- PyPA pip-audit: https://github.com/pypa/pip-audit
- GitHub artifact attestations: https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations
- SLSA provenance: https://slsa.dev/spec/v1.1/provenance
