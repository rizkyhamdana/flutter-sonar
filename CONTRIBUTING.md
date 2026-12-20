# Contributing

Use English throughout the distribution. Keep shared decisions in SKILL.md and platform details in the relevant guide. Include an anonymized reproduction, the expected outcome and a counterexample. Preserve the ability to use Sonar independently of Flutter Keel.

Run from the repository root with Python 3.10 or later.

```sh
python3 validate.py
python3 -m unittest discover -s tests -v
```

When Claude Code is available, run both manifest checks.

```sh
claude plugin validate .claude-plugin/plugin.json --strict
claude plugin validate .claude-plugin/marketplace.json --strict
```

For a release, align the version in all plugin manifests and the changelog. Test installation from the archive in an empty project. Run the [evaluation cases](EVALUATION.md) in the clients you intend to support and record client versions, scope, failures and missing evidence. Keep private paths, tokens and device identifiers out of fixtures.
