# State, design and regression tests

## Decide which completion owns a write

Identify the state slot and every producer, including refresh, retry and pagination. For replaceable reads, issue a generation only after validating input. Share it across operations replacing the same slot. Keep independent keys independent. Comparing the query string alone fails when the same query is repeated.

Before each write after an async gap, check owner lifetime, session identity and current generation as applicable. Apply the same check to errors and cleanup in finally. Check again after any further await. Cancellation may save work but can race a completion. For durable writes, reconcile with the server before retrying.

Test with controlled futures. Start A, then B. Complete A while B is pending and check that B remains loading. In separate runs complete B first and then deliver A as either success or failure. Verify B remains visible. Repeat with closure between request and completion. Include refresh versus new input when they share a slot. Confirm the latest valid failure still reaches the user.

Trace one interaction from input to visible state. Identify the owner, lifetime and allowed writers of each value. Keep state close to its consumers and derive redundant values from one source.

Before introducing a layer, package or state framework, show the problem left by the current approach. Compare migration cost, compatibility and testability. Keep independent refactors outside a local fix. Respect existing architecture decisions and exceptions.

For a double tap, session change, screen disposal or overlapping requests, decide whether to cancel, ignore stale results, queue or coalesce work. Ignoring the response cannot undo a server-side effect.

## Choose evidence

- Use unit tests for transitions and business rules. Control completion order directly instead of relying on arbitrary delays. Exercise stale errors and loading flags as well as successes.
- Use widget tests for visible outcomes, interaction, accessibility and error recovery.
- Exercise native plugins, permissions and persistence across restarts with integration tests or devices. Describe what mocks cannot establish.
- For regressions, demonstrate failure before the change and success afterward where feasible. Run relevant project checks. Distinguish pre-existing failures with a baseline.

In reviews, prioritize by user impact and likelihood. Provide a location, trigger, visible consequence and reproducible check. State any important coverage gap even if no defect is confirmed.
