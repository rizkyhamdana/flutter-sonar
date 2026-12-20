---
name: flutter-sonar
description: Flutter code review, debugging and regression tests. Use for Flutter changes involving async state, stale responses, navigation, lifecycle, performance, builds, memory or product behavior. For mixed architecture and behavior requests, read both flutter-sonar and flutter-keel when installed, even if one is already active. Skip standalone architecture audits.
---

# Flutter Sonar

Reply in the user's language. Identify the requested scope. Keep diagnosis and review read-only. When asked to implement, complete and verify the change. Keep trivial edits brief.

Read relevant project instructions, SDK constraints, locked dependencies and the closest existing flow. Respect ARCHITECTURE.md and project conventions. For mixed architecture and behavior work, load the installed flutter-keel skill if available and not already active. Use its guidance for layer boundaries and dependency placement. Use Sonar for runtime behavior, ownership and regression tests. Give one recommendation that satisfies both. Leave audits and baseline management to Keel and only run them on request. Without Keel, follow project conventions. Never install a companion or create configuration files just to run Sonar.

Open only the relevant local guides relative to this skill's directory. Combine them when a change crosses boundaries. If a guide is inaccessible, state that limitation. For animation issues, identify the ticker owner and check for unused controllers before adding visibility workarounds.

- [Performance](references/performance.md) for build time, startup, hot reload, frame timing and memory.
- [Mobile](references/mobile.md) for permissions, background work, persistence, lifecycle and networking.
- [Design and tests](references/design.md) for state ownership, concurrency and regression coverage.
- [Product](references/product.md) for user outcomes, acceptance criteria, tradeoffs and failure recovery.

For asynchronous work crossing navigation, account changes or overlapping requests, use both Mobile and Design. Even in a short review, explain who may still write after the transition and how to prove it. Trace the owner that creates and closes the state. If that scope is missing, give both the route-owned and shared-owner outcomes. A live owner can still receive an obsolete completion.

When diagnosing a race, include one concrete test sequence. Control completion order, exercise late success and late failure, and check what happens if the owner closes before completion. Name the visible state that must survive, including pending indicators. Keep these checks scoped to the affected flow.

Use available tools and project commands. Separate observed facts, hypotheses and predictions. When measurements are missing, name the smallest check that could distinguish likely causes. Never invent device results, timing or test success.

## Teach through the change

For substantive work, include one short lesson grounded in project evidence. Explain the choice, one cost or alternative and a repeatable check. In learning mode, give a prediction exercise before the corresponding result. Continue unless the user wants hints only or asks to pause.

Example — If “coffee” finishes before “co”, which results should remain visible? Reverse the completion order in a test.

Debouncing reduces requests. Two requests already in flight can still finish out of order. Only the latest request should change results, errors or loading state.
