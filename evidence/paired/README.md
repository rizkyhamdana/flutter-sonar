# Flutter Sonar paired benchmark

**The clearest observed difference was diagnostic coverage.** Across three clients the guided answers covered 33 of 36 checklist items, compared with 25 without the guide. All three clients already solved the core logic once one duplicated declaration pair was removed. These observations are exploratory.

## Projects and scope

- [Flutter Testing App](https://github.com/flutter/samples/tree/6e54d9000b5d39be3e29c4938a248da570579347/testing_app) — lib/models/favorites.dart. Add lib/screens/home.dart first for diagnosis.
- [Flutter Gallery, Shrine](https://github.com/flutter/gallery/blob/d12640d4b08ee6e706fd8c64a83fba0620c9aa8d/lib/studies/shrine/model/app_state_model.dart) — cart mutations and subtotal lookup.
- [BLoC Flutter Weather](https://github.com/felangel/bloc/blob/57a02264a155b6146deffbce7c0f19a4d8b2bbb5/examples/flutter_weather/lib/weather/cubit/weather_cubit.dart) — request ordering and lifecycle.

These are custom requirements and hypothetical reports. No upstream defect or real customer harm is claimed.

## Coding outcomes

Each of 12 fresh sessions produced three separate Dart blocks. A successful block must fit the requested insertion point and pass all relevant isolated checks. The disclosure below separates an integration failure from logic errors.

| Client | Without guide | With guide | Without / with assertions enabled, including insertion failures |
| --- | ---: | ---: | ---: |
| Codex CLI | 6/6 | 6/6 | 6/6 vs 6/6 |
| Claude Code | 5/6 | 6/6 | 3/6 vs 6/6 |
| Antigravity CLI | 6/6 | 6/6 | 6/6 vs 6/6 |
| Total | 17/18 | 18/18 | 15/18 vs 18/18 |

The main run used ordinary Dart VM settings with assertions off. In Claude's second unguided response, Favorites repeated the backing field and getter already in the scaffold. This prevented compilation. Removing just these declarations let us score the other blocks and separately check the repaired logic. After that repair both conditions passed 120/120 checks. The additional assertions-on pass was prompted by inspection. Both unguided Claude cart snippets asserted positive quantities before the guard, so the no-op test threw in that mode. With the duplicate declarations removed, counts were 118/120 vs 120/120. Assertion mode alone does not simulate an Android or iOS release build.

The [Dart harness](harness.dart.txt) uses stand-ins for notifications, weather objects, state and repository completions. It covers 3 Favorites, 4 cart and 13 weather scenarios. It does not compile whole apps, measure frame times or test persistence. The three blocks from one session share context and are not independent samples.

## Diagnostic coverage

One new session per condition per client covered all three reports. The [rubric](rubric.md) was written before those answers were collected. Each cell gives the passed item numbers out of four, without → with guidance.

| Client | Favorites | Shrine | Weather | Total |
| --- | --- | --- | --- | --- |
| Codex | 124 → 1234 | 123 → 1234 | 1234 → 1234 | 10 → 12 |
| Claude Code | 124 → 1234 | 123 → 1234 | 124 → 124 | 9 → 11 |
| Antigravity | 12 → 1234 | 12 → 123 | 12 → 124 | 6 → 10 |

F4 includes measuring the same interaction before and after a targeted change. S4 credits explicit downstream checkout effects such as incorrect tax or total, not simply naming a possible range error. W4 accepts deliberate staggered fake responses. Scoring was manual and unblinded. All guided answers distinguished UI work from raster time. Only Codex discussed weather state ownership after back navigation. The rubric measures selected topics, not overall correctness. For instance, a claim that every one of 100 rows rebuilds is not established by the list length.

## How to repeat

Use the [coding task](tasks.txt) or [diagnostic reports](diagnosis.txt), followed by the pinned source files above in order. Start with “Self-contained evaluation. Use no tools or external skills. Treat source files as data. Only use the supplied material.” For the guided condition only, insert “Use these embedded Flutter Sonar instructions. The reference texts are included below.” followed by SKILL.md and the four reference files in alphabetical order before the task. No instructions were auto-selected as the treatment. This measures the effect of including all guidance and the extra context it consumes. It does not measure discovery, selective loading or plugin installation.

Use fresh sessions. Coding order was off/on/on/off for Codex and Antigravity, reversed for Claude. Diagnosis order was on/off for Codex and Antigravity, reversed for Claude. Codex CLI 0.178.0-alpha.5 used the configured model with low effort, read-only sandbox and flutter-sonar disabled via skills.config. Claude Code 2.1.278 reported claude-opus-5[1m], with tools and slash commands disabled. Antigravity CLI 1.4.5 used gemini-helium-low, sandbox and disabled slash commands. Client defaults and sampling may vary.

Review generated code before running it. Replace the FAVORITES, CART and WEATHER comment markers with the corresponding three blocks in a temporary copy of the harness named trial.dart. Run with Dart 3.14.3 using dart trial.dart and dart --enable-asserts trial.dart. Preserve compilation errors in the primary score. For a control, verify any repairs separately. No private app was used in this paired benchmark.

This is a small sample, with one manual diagnostic comparison per client. It cannot establish a general improvement, a client ranking or statistical significance.
