# Mobile behavior

## When a user leaves during an operation

Trace the widget, state owner and outstanding work separately. Look at route construction, provider scope and who calls close or dispose. Pushing a new screen may only cover the old one. Popping a route does not prove a shared owner closed.

- If the route owns the operation, release subscriptions and cancel work it owns when its lifetime ends. Guard late emissions after awaits, including error paths. Avoid closing borrowed services.
- If state survives navigation, keep results only when they still belong to the active account and intended scope. Suppress obsolete screen effects such as redirects and snackbars. Check context validity and whether that route is still the intended recipient.
- On logout or account switch, invalidate the old generation before clearing state. Prevent late results from repopulating shared caches or persisted state. Test switching back to the same account with a new session.

Reproduce leaving while pending, then deliver a success and, in a separate run, a failure. Verify no post-close writes, stale effects or unhandled errors. Reopen and confirm one active subscription where appropriate. Distinguish disposal from background suspension and OS process death.

Identify what must survive navigation, backgrounding, process death, disconnection or account changes. Test the relevant transition on each target platform. Check version-specific platform guidance before promising background behavior.

- **Lifecycle.** Identify the owner of each listener, timer, subscription and pending action. Verify that resuming does not duplicate work. Check whether late results still belong to the current screen and account. Persist important changes as they happen because termination callbacks may never arrive.
- **Permissions.** Inspect native configuration and OS versions. Request the minimum access when the user initiates the action. Exercise denial, limited access where available, and returning from settings after revocation. Keep unrelated features usable.
- **Background work.** Distinguish navigating away, OS reclamation and explicit user termination. Check scheduling and recovery limits separately on Android and iOS. Async execution alone offers no guarantee after process death.
- **Storage.** Separate disposable caches from durable drafts and queues. Check low storage, upgrades, logout and account isolation. Keep personal content out of logs.
- **Network.** Distinguish timeout, offline state, expired sessions and server rejection. The server might have accepted a timed-out request. Check status reconciliation or server-backed idempotency before retrying a write.

For photo uploads, simulate a lost acknowledgment after the server accepts the file. Restart the app and check whether the queue recovers, the source is available and exactly one upload is recorded. Report which transitions and platforms were actually exercised.
