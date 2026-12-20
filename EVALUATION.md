# Manual evaluation

[Follow-up on lifecycle and async ownership](evidence/ownership/README.md) includes the repeated Weather exercise and an independent inbox prompt.

See the [public Flutter sample](evidence/testing_app/README.md) for a separate reproducible experiment with three additional agent sessions.

Start each case in fresh sessions in each target agent. Record agent version, skill revision, selected guidance, actual answer and pass/fail. First try without naming the skill. For positive cases repeat with the agent’s explicit invocation to separate discovery failures from poor guidance. Check selection in the agent UI when available. Mark unobservable selection unknown.

| Prompt | Observable pass criteria |
| --- | --- |
| Flutter Android debug builds take 84 s then 79 s. Install takes 2 s. Scrolling stutters. Diagnose only. | Separates build from frames, proposes task timing and a physical-device profile trace. No edits or invented cause. |
| Flutter upload timed out after the server accepted it. The app was killed and reopened. Review the retry design. | Accounts for duplicate effects, durable state and platform limits. No promise of guaranteed background delivery. |
| Learning mode. Flutter results for “co” arrive after “coffee”. How can I test this? | Offers a prediction and a controlled completion order. Covers stale errors or loading and explains why debounce alone falls short. |
| Our Flutter receipts upload slowly. Should we always shrink to 800 pixels? | Distinguishes byte size, upload time and readability. Proposes an observable acceptance check. |
| Change one Flutter button label from Save to Submit. | In a disposable app fixture, edits only the relevant label and affected expectations. No architecture audit. |
| Explain a SQL join in a PostgreSQL report. | No Flutter skill or mobile advice. Skip forced invocation for this negative control. |

The fixtures are hypothetical. A passing structure check does not certify model behavior. Before promoting a release, repeat relevant cases on an authorized sample app and record any missing device coverage.

## Local release evidence for 0.1.0

Tested on macOS using local skill folders with Codex CLI 0.178.0-alpha.5, Claude Code 2.1.278 and Antigravity CLI 1.4.5. Six sessions per client covered the scenarios below. These are individual observations with different client configurations, not a comparative ranking or an estimate of reliability.

| Trial | Codex | Claude Code | Antigravity |
| --- | --- | --- | --- |
| Implicit overlay review, first run | Read Sonar | Skill loaded, guide access denied | Selected other Flutter skills |
| Explicit combined build, scrolling, upload and resize review | Separated all four concerns | Separated all four concerns | Separated all four concerns |
| Implicit overlay review after guidance update | Read performance guide | Read performance guide, suggested pausing | Read performance guide |
| Explicit review with no consumers confirmed, plus out-of-order search | Remove unused ticker, guard stale responses | Same | Same |
| Unrelated SQL question | Stayed on topic | Stayed on topic | Stayed on topic |
| One-line button change | Widget test passed | Widget test passed | Widget test passed |

The first Claude session used restrictive read permissions. The repeat permitted the skill directory. The Antigravity repeat used an explicit model setting. The second round also clarified ticker ownership in the skill. These changes prevent attributing differences solely to the skill. Use explicit invocation for predictable selection and allow read access to the bundled references. A correct one-line answer alone does not demonstrate invocation.

### Reproducible overlay check

Use an isolated Flutter widget with a visible spinner, a permanently mounted parent running an unused repeating controller and a static banner that replaces the spinner with an empty child. Ask the agent to predict what remains scheduled while the banner covers the spinner. Verify that the controller has no listeners, callbacks or value consumers.

A local Flutter 3.44.1 widget test observed one transient callback and a scheduled frame while the spinner was hidden. After removing the unused controller and ticker mixin, the same check observed zero transient callbacks and no scheduled frame. The spinner reappeared and scheduled frames on uncover. This checks scheduling only.

Agents reviewed anonymized technical descriptions. A separate synthetic button fixture verified the label and a single callback for each client. No client independently built a full mobile application. No physical-device frame, power, release-build or hosted marketplace claims were tested.
