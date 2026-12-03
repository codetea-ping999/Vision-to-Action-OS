# Agent instructions

Read [docs/PRODUCT_SPEC.md](docs/PRODUCT_SPEC.md) before implementation. Treat its decisions as proposals until approved.

- Preserve original thought and decision records. Separate proposed, approved, and actual states.
- Never invent deadlines, available hours, completed evidence or test results. Record unknowns explicitly.
- Define each milestone by outcome, artifacts, acceptance tests, dependencies and residual risks.
- Implement small vertical slices; one focused PR per slice. Check open work before starting and avoid conflicting changes.
- Keep scheduling deterministic, explainable, independent of AI, and tested against dependency/capacity/deadline invariants.
- Start with Phase 0 A only: local scaffold, validated domain types, persistence migration, synthetic fixtures and unit tests. Defer external connectors, LLM services, and public deployment.
- Do not add personal information or real schedules to this public repository. Use synthetic fixtures and ignore local data, secrets, and logs.
- AI outputs are untrusted proposals; validate and require explicit approval before changing an accepted plan or external system.
- Document setup, test commands, observed results, untested cases, assumptions, and next smallest action in each PR. No merge without normal review and applicable checks.
- Do not choose a license or introduce paid services without owner approval.
