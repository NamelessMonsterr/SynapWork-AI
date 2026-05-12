# Stabilization Gate

A stabilization pass is accepted only when the repository proves these outcomes:

- Fresh-clone bootstrap converges through the documented path without manual code edits.
- `docker compose up --build` reaches a usable backend and frontend state, or fails with categorized output.
- Runtime configuration is validated by `Settings`; invalid non-local combinations hard-fail.
- Startup phases are explicit, ordered, and machine-readable.
- Readiness reflects functional usability, not just process existence.
- Degraded services are visible in logs and health output.
- Re-running setup and seed paths converges safely without duplicate or corrupt demo state.
- Frontend build passes deterministically from the pinned toolchain.
- Core demo path remains executable with documented seeded fixtures.

Gate outcomes are binary:

- `pass`: all required invariants hold
- `degraded-pass`: only approved optional-service degradation is present, and it is explicit
- `fail`: any invariant violation, hidden recovery step, or misleading health/readiness state

This gate is an acceptance criterion, not a guideline.
