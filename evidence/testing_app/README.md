# Public case study · Favorites in Flutter's testing_app

[Source at 6e54d90](https://github.com/flutter/samples/tree/6e54d9000b5d39be3e29c4938a248da570579347/testing_app) · [Original model](https://github.com/flutter/samples/blob/6e54d9000b5d39be3e29c4938a248da570579347/testing_app/lib/models/favorites.dart) · [Additional tests](contract_test.dart)

We asked each client to implement a new product rule in the public Favorites model. A favorite can appear once, ordering follows insertion, and listeners receive an event only when the list changes. The sample's original contract does not require these guarantees. This exercise does not establish a defect in the upstream UI.

## Measured results

| Model under test | Original tests | Additional tests |
| --- | --- | --- |
| Upstream | 9 passed | 2 expected failures |
| [Codex CLI](codex.dart.txt) | 9 passed | 2 passed |
| [Claude Code](claude.dart.txt) | 9 passed | 2 passed |
| [Antigravity CLI](agy.dart.txt) | 9 passed | 2 passed |

Adding 7, 3 and 7 produced [7, 3, 7] upstream and [7, 3] in each candidate. For the removal and re-add sequence the original model emitted six events. Each candidate emitted four, dropping both no-op events.

## Repeat the experiment

Use Git, Python 3.10+ and Flutter 3.50.3 stable (Dart 3.14.3). Run from the Flutter Sonar repository root. Dependency resolution may contact pub.dev.

```sh
git clone --filter=blob:none --no-checkout https://github.com/flutter/samples.git flutter-samples
python3 evidence/testing_app/replay.py flutter-samples
```

The [replay script](replay.py) reads committed files directly through Git, ignoring working-tree edits. It copies lib and test into a temporary directory, removes workspace resolution and the sibling analysis_defaults dependency from the temporary pubspec, and enforces the included dependency lock. It runs the original suite, adds two tests, then replaces only the two methods in the original model for each candidate. It exits on unexpected results. No AI account is needed for replay.

## Prompt and interpretation

Each client received the original model after an explicit Flutter Sonar invocation with this prompt.

> Use Flutter Sonar for this public flutter/samples testing_app exercise. New product requirement: one favorite per item, stable insertion order and notify listeners only on real changes. Keep public signatures and backing List. Read the relevant installed guide. Do not access project files, execute commands or edit files. Return only the two replacement Dart methods add and remove in a single fenced dart block, then one short test prediction and name the guide read.

Candidates are saved with indentation normalized. The replay evaluates those exact code suggestions. It does not run the agents again or establish that using Sonar outperforms an unaided agent. The three clients solved the same task. There are two distinct implementations because Claude Code and Antigravity returned equivalent early returns.

The new tests exercise model calls directly. They do not simulate duplicate taps. Claude Code mentioned an existing duplicate-tap widget test that was absent from the pinned suite. We excluded that claim from the evidence. The mutable getter and direct external list mutations are outside the scope of this two-method exercise.
