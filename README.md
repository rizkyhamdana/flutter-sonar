<p align="center">
  <img src="brand/logo.png" width="152" alt="Flutter Sonar paper boat above a sonar pulse">
</p>

<h1 align="center">Flutter Sonar</h1>
<p align="center"><strong>Find the cause. Test the fix. Learn from the result.</strong></p>
<p align="center">
  <a href="https://github.com/rizkyhamdana/flutter-sonar/actions/workflows/check.yml"><img alt="Package checks" src="https://github.com/rizkyhamdana/flutter-sonar/actions/workflows/check.yml/badge.svg"></a>
  <a href="https://github.com/rizkyhamdana/flutter-sonar/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/rizkyhamdana/flutter-sonar?color=058a89"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-071D37"></a>
</p>
<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#a-bug-you-can-reproduce">Example</a> · <a href="#benchmark">Benchmark</a> · <a href="evidence/testing_app/README.md">Replay the tests</a>
</p>

**Flutter Sonar** is an [Agent Skill](https://agentskills.io/) for debugging Flutter apps on Android and iOS. It guides your coding agent to isolate a symptom, test a diagnosis and explain one engineering decision you can verify yourself.

A slow second build and choppy scrolling call for different measurements. A screen can disappear while its requests keep running. Sonar helps your agent investigate those distinctions before changing the code.

## Quick start

**Install directly from GitHub Releases** with Node.js 18+ and npm. This version-pinned command works independently of npm registry availability.

```sh
npx -y --package=https://github.com/rizkyhamdana/flutter-sonar/releases/download/v0.1.3/flutter-sonar-0.1.3.tgz flutter-sonar
```

Append `install --global` for non-interactive setup. You can also append any command below in place of using the registry shorthand.

### npm registry shorthand

Use these shorter commands once [flutter-sonar on npm](https://www.npmjs.com/package/flutter-sonar) is published by rizkyhamdana.

Run the interactive installer with Node.js 18+ and npm. Choose your scope, the agents you use and whether to include Flutter Keel.

```sh
npx flutter-sonar
```

**Prefer one command for all your Flutter projects?** Run this from any directory and open a fresh agent session.

```sh
npx flutter-sonar install --global
```

The CLI detects Codex, Claude Code and Antigravity from their configuration directories or commands on PATH. It selects all three if none are detected. Override the selection with `--agents all` or a comma-separated list such as `--agents codex,claude-code`. For Antigravity use `antigravity`.

### Manage an installation

| Command | What it does |
| --- | --- |
| `npx flutter-sonar install -g --dry-run` | Preview changes without writing skills or rules |
| `npx flutter-sonar install` | Install in the current Flutter project root |
| `npx flutter-sonar install -g --solo` | Install Sonar alone without pairing rules |
| `npx flutter-sonar doctor` | Check selected skill files, pairing rules and recorded version |
| `npx flutter-sonar@latest update` | Apply the latest npm package and restore missing managed files |
| `npx flutter-sonar uninstall` | Remove managed files and pairing blocks, preserving pre-existing skills |
| `npx flutter-sonar --version` | Print the CLI version |

Doctor, update and uninstall prefer the managed project in the current directory, then the global installation. Pass `--global` or `--project` to choose explicitly. Append `--dry-run` before making changes. Update uses the running package, so use `@latest` to fetch the newest version.

### What pairing does

Try asking “Refresh sometimes overwrites my latest selection. Should the page call the repository directly? How do we test the fix?”

| Flutter task | Guidance |
| --- | --- |
| Architecture and runtime behavior together | Keel checks layer boundaries. Sonar traces state changes and regression tests. |
| Architecture audit only | Keel |
| Runtime debugging only | Sonar |

The CLI bundles Sonar, [Flutter Keel](https://github.com/rizkyhamdana/flutter-keel/tree/65104ea1f0b48ce558977ccb051c3503ae809210) and four Keel commands. Global setup uses `~/.agents/skills` for Codex and Antigravity and `~/.claude/skills` for Claude Code. It adds a marked Flutter block to selected user files in `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md` and `~/.gemini/GEMINI.md`. Project setup uses the corresponding project root files. Local guidance takes precedence. Agent selection can vary. See the [evaluation](EVALUATION.md).

<details>
<summary>Updates, previous versions and removal</summary>

The CLI records ownership in `.flutter-sonar/installation.json` under your home or project directory. Keep this file for updates and removal. Review local edits if a conflict stops a command. To switch agents or pairing mode, uninstall the managed setup first. Uninstall may leave empty instruction files.

For a previous global installation, run `npx flutter-sonar install -g --agents all` to register matching files. Earlier files remain user-owned. Use `npx flutter-sonar --unpair` to remove matching legacy global blocks. The previous `--global-pair` option still works. Avoid combining the legacy project pairing script and managed project installation in the same directory.

The [GitHub package](https://github.com/rizkyhamdana/flutter-sonar/releases/download/v0.1.3/flutter-sonar-0.1.3.tgz) contains the CLI and both bundled skills.

</details>

### Install Sonar alone

From a Flutter project, use the [Skills CLI](https://github.com/vercel-labs/skills) and select your agent.

```sh
npx skills add rizkyhamdana/flutter-sonar --skill flutter-sonar
```

Or download the [v0.1.3 archive](https://github.com/rizkyhamdana/flutter-sonar/releases/download/v0.1.3/flutter-sonar-v0.1.3.zip), extract it and run `python3 install.py` from the extracted folder for a personal installation. Use Python 3.10 or later. Choose one installation method per client.

| Local client | Try this after installation |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `$flutter-sonar Review why my second Android build still takes 79 seconds.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/flutter-sonar Trace what happens when I leave this screen during an upload.` |
| [Antigravity](https://antigravity.google/docs/skills/) | `Use flutter-sonar to investigate dropped frames when I tap a favorite.` |

Open a fresh session. Automatic selection depends on the client. Name the skill when you want to make the choice explicit. The guides are in English and the agent replies in your language.

<details>
<summary>Manual installation, project scope and updates</summary>

Copy the complete [skill folder](skills/flutter-sonar) into one parent directory below. The resulting path should end in `flutter-sonar/SKILL.md`.

| Client | Personal | Project |
| --- | --- | --- |
| Codex and Antigravity | `~/.agents/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |

For a shared project run `python3 install.py --project /path/to/app` from the extracted release. The installer checks both destinations, skips identical installs and stops on conflicts. Back up any changes before replacing a previous copy. To uninstall, remove only the installed flutter-sonar folders.

Antigravity may prefer a copy under `~/.gemini/config/skills/`. Local installations do not provision remote sessions. This repository also includes plugin manifests for Claude Code, Codex and Cursor. The three-client evidence below covers local skills.

</details>

## A bug you can reproduce

> Learning mode. I searched for London, then Tokyo. The screen showed Tokyo for a second and switched back to London. What should I test?

**Predict the outcome.** Tokyo finishes first. What happens if London fails a moment later?

An old request can replace the latest success with an error or clear a spinner that belongs to another request. Checking whether the screen is mounted only answers part of the question.

1. Start London, then Tokyo. Control completion order with two futures.
2. Finish Tokyo first. Deliver London's success and failure in separate runs. Tokyo should stay visible.
3. Repeat while leaving the screen. Check who closes the state owner and whether a shared store can still accept stale data.

For replaceable reads, check both owner lifetime and request identity before committing results, errors or cleanup. The [design guide](skills/flutter-sonar/references/design.md) explains why a query-string comparison fails when someone searches for London again.

## Benchmark

We ran a small [paired evaluation](evidence/paired/README.md) across **18 sessions** using Flutter Testing App, Shrine from Flutter Gallery and BLoC Flutter Weather. Each diagnostic answer was scored against [12 published criteria](evidence/paired/rubric.md).

| Client | Coverage without Sonar | Coverage with Sonar | Code blocks passing without → with |
| --- | ---: | ---: | ---: |
| Codex CLI | 10/12 | 12/12 | 6/6 → 6/6 |
| Claude Code | 9/12 | 11/12 | 5/6 → 6/6 |
| Antigravity CLI | 6/12 | 10/12 | 6/6 → 6/6 |
| **Total** | **25/36 (69.4%)** | **33/36 (91.7%)** | **17/18 → 18/18** |

**What changed?** All three guided answers separated UI work from raster work. The single code insertion failure came from duplicate declarations. Removing those declarations brought both variants to 120/120 isolated checks with assertions off.

The coverage score measures topics addressed in one diagnostic answer per client per condition. Scoring was manual and unblinded. The guided prompts included all four guides, adding context. These results do not establish a general accuracy or speed improvement.

### Follow-up checks

- **Lifecycle and state ownership.** After the first comparison, we revised the guidance and repeated the Weather review three times per client. [All nine guided responses](evidence/ownership/README.md) covered request order, stale errors, owner lifetime and controlled tests. All three new implementations passed 17 Weather checks. With assertions enabled, one Claude cart answer still threw on nonpositive input.
- **Public Flutter replay.** Each proposed Favorites implementation passed [nine upstream tests and two new requirements](evidence/testing_app/README.md). Replay the saved proposals without an AI account.
- **Installed skills.** The [client evaluation](EVALUATION.md) covers discovery, explicit invocation and cases where another skill was selected.

## Choose a guide

| When you see… | Start here |
| --- | --- |
| Slow launches, repeated builds, dropped frames or memory growth | [Performance](skills/flutter-sonar/references/performance.md) |
| An upload interrupted by backgrounding, logout or lost connectivity | [Mobile behavior](skills/flutter-sonar/references/mobile.md) |
| Stale results, state ownership questions or a regression | [Design and testing](skills/flutter-sonar/references/design.md) |
| A feature request with competing user outcomes | [Product decisions](skills/flutter-sonar/references/product.md) |

Sonar works independently and respects your project's conventions. For architecture rules and debt tracking, see [Flutter Keel](https://github.com/rizkyhamdana/flutter-keel).

## Legacy project pairing with the Skills CLI

For a mixed review, Keel checks where a change belongs. Sonar traces what happens when the user leaves a screen or requests finish out of order. Try asking *“Should the page fetch data directly? Refresh sometimes overwrites my latest selection. How should we test this?”*

Skip this section if you used global pairing. Installing the skills alone leaves selection to the agent. For consistent project guidance, run the following from the Flutter project root. Skip the first line if Keel is already installed locally.

```sh
npx -y skills add rizkyhamdana/flutter-keel -a codex claude-code antigravity -y
npx -y skills add rizkyhamdana/flutter-sonar --skill flutter-sonar -a codex claude-code antigravity -y
python3 .agents/skills/flutter-sonar/scripts/pair.py
```

Alternatively, with Keel installed locally, run `python3 install.py --project /path/to/app --with-keel` from the extracted Sonar archive for a fresh install.

The opt-in setup adds a marked block to `AGENTS.md`, `CLAUDE.md` and `GEMINI.md`, creating missing files. It preserves existing instructions and skips identical blocks. Review project rules for contradictions and open a fresh session. Remove the blocks between the flutter-sonar markers to undo pairing. No changes to Keel or global settings are required. See the [routing evaluation](EVALUATION.md) for limitations.

## Contributing

Share a minimal, anonymized reproduction and the behavior you expected. See [contributing](CONTRIBUTING.md), the [changelog](CHANGELOG.md) and the [MIT license](LICENSE).

Independent project. No affiliation with Flutter or SonarSource. No SonarQube integration.
