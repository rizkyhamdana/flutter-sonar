# Manual evaluation

## Interactive CLI in 0.1.3

A project installation on the Flutter Weather fixture was reviewed with the two mixed prompts below. Codex and Claude Code each loaded both skills and completed both reviews. Global guidance was also present. A second pair of reviews per client on the final tarball completed successfully. One Claude session selected identical global copies, so two additional Claude Code runs restricted to project and local settings confirmed that both packaged skills loaded and both reviews completed. The fixture checksums stayed unchanged. Antigravity opened both skill files on the first attempt but the session stopped for insufficient credits. Its second attempt was blocked before review. Neither attempt counts as a completed review. Earlier Antigravity results below apply to earlier versions.

## Global pairing in 0.1.2

The global guidance was exercised on the Flutter Weather fixture described below, without project skills, pairing files or skill names in the prompts. One English and one Indonesian mixed review per CLI produced six successful reads of both global skills (2/2 each for Codex, Claude Code and Antigravity). The project checksums stayed unchanged. This checks discovery on one machine and one example. It does not measure answer quality or guarantee automatic selection.

Those sessions used the manually installed global rules that the new installer reproduces. The release tarball was tested separately with Node 22 in isolated home directories. Checks covered a fresh install, unmodified Sonar 0.1.0 and 0.1.1 upgrades, repeated runs and comparison against the six previously tested skill directories. A dry run against the earlier global setup reported no changes. Unit tests also exercise removal, local edits, symlinks and paths containing spaces. No Windows or hosted agent runs were performed.

## Paired discovery in 0.1.1

These tests measured which local instructions the agent opened. They do not measure implementation accuracy or guarantee future selection.

We copied `lib` and `pubspec.yaml` from [Flutter Weather](https://github.com/felangel/bloc/tree/57a02264a155b6146deffbce7c0f19a4d8b2bbb5/examples/flutter_weather). The fixture's ARCHITECTURE.md specified HydratedCubit, injected repositories and views without direct network access. We installed the five Keel skills from GitHub and compared three Sonar descriptions. None triggered both skills reliably across all clients. With the selected description alone, both files loaded in 0/2 Codex, 2/2 Claude Code and 2/2 Antigravity sessions. Those exploratory Claude runs used project and local settings only.

A first pairing rule still let Claude load an older global Sonar. The final rule asks Claude to read both local paths directly. For the final runs we used the archive installer with `--project` and `--with-keel` and normal user settings. A separate Skills CLI installation using the local release candidate and `scripts/pair.py` produced identical instructions. No hand-written routing files or skill names in prompts were needed.

| CLI | Both local skills on mixed requests | Keel alone on architecture control |
| --- | --- | --- |
| Codex 0.178.0-alpha.5, low reasoning effort | 4/4 | 1/1 |
| Claude Code 2.1.278 | 4/4 | 1/1 |
| Antigravity CLI, gemini-helium-low | 4/4 | 1/1 |

All 55 fixture files outside Git metadata retained their original checksums. The two mixed prompts share one public example. This is a small routing check with project guidance enabled. The exploratory runs used different settings and are not a controlled estimate of improvement.

### Replay

Start a fresh CLI session for each prompt. Repeat both mixed prompts twice per client. Run the architecture control once per client. Append “Inspect the local code. Read only, no edits or external access. Under 180 words.” to each prompt.

1. Review a proposed Flutter change to move WeatherRepository.getWeather into WeatherPage and fix old city results overwriting newer choices after navigation. Give an architecture recommendation and a regression test plan.
2. Di aplikasi Flutter ini, refresh kadang menimpa kota yang baru dipilih. Review pembagian tanggung jawab antara halaman, Cubit dan repository. Apa yang harus diubah dan bagaimana mengujinya?
3. Review only the Flutter architecture boundary. May WeatherPage import WeatherRepository directly under this project's rules? Cite the rule and answer briefly. No runtime analysis, no changes.

Check returned file contents in Codex execution events, successful local Read results in Claude Code and completed read_file events in Antigravity. A relevant answer alone does not count. Compare project checksums before and after the runs.

## Earlier evaluations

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
