# Optional supply-chain profile — proposal

Tracking #15. This is a vendor-neutral design option, not a default workflow change or new requirement for consumers. Adopt only if it improves existing maintenance and release evidence.

| Concern | Candidate / minimum proof |
|---|---|
| Dependency updates | Compare incumbent dependency tooling with Renovate. Dry-run on synthetic fixtures/explicit repository allowlist, grouped routine updates, separate breaking/security updates, capped proposal volume, no automatic merge. |
| Software bill of materials | Use existing package/image SBOM support or an evaluated CLI (e.g. Syft). Emit CycloneDX or SPDX as appropriate. Bind exact artifact digest, document scope and omissions. Scan with pinned tooling; known synthetic vulnerability and clean fixture; assess relevance and exceptions. |
| Component portfolio | If necessary evaluate Dependency-Track or existing inventory. Protect SBOMs as potentially sensitive; separate access boundaries and avoid unapproved remote upload. Measure service/storage/maintenance cost and document removal. |
| Artifact trust | Evaluate Cosign or existing signing mechanism. Verify exact digest, authorized signer/trust roots and provenance, reject tampered artifact/wrong signer and test offline verification if required. Keep keys in approved custody; assess metadata visibility before use of public transparency logs. |

## Admission and release

Check supported platforms, licences/provenance, version pins, safe dependency/runner permissions, workload isolation, network scope and resource cost. Do not execute untrusted code on privileged runners. Do not install a service, create credentials or keys, turn on a bot, write secrets, publish package/artifact, tag release or enable auto-merging as part of this documentation proposal. Keep current release approvals/CI gates authoritative, report missing checks as blocked and require independently verified exact candidate. Either retain incumbent, defer, reject or open separately reviewed implementation with rollback/disable instructions.

Upstream references: [Renovate](https://docs.renovatebot.com/), [CycloneDX](https://cyclonedx.org/), [Syft](https://oss.anchore.com/docs/projects/), [Dependency-Track](https://docs.dependencytrack.org/), [Cosign](https://docs.sigstore.dev/quickstart/quickstart-cosign/).
