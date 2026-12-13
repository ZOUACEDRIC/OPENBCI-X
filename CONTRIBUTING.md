# Contributing to OPENBCI-X

Thank you for helping build an open, reproducible BCI research platform. Contributions of code, experiments, documentation, testing, design and constructive discussion are welcome.

## Before you start

- Read the README, roadmap, safety policy and Code of Conduct.
- Search existing issues and discussions before opening a new one.
- For substantial changes, open an issue or discussion first so we can agree on scope.
- Never upload identifiable human EEG data, personal information, credentials or data without documented permission.

## Good first contributions

- Improve installation instructions across operating systems.
- Add unit tests for signal-processing utilities.
- Document EEG channel naming and units.
- Add a reproducible synthetic-signal example.
- Review scientific references and dataset licenses.
- Improve accessibility and usability of plots.

## Development setup

```bash
git clone https://github.com/ZOUACEDRIC/OPENBCI-X.git
cd OPENBCI-X
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
pytest
```

## Pull request workflow

1. Fork the repository.
2. Create a focused branch, e.g. `feat/add-bandpower-feature`.
3. Make a small, testable change.
4. Add or update tests and documentation.
5. Run `pytest` and ensure formatting/lint checks pass when configured.
6. Open a pull request describing the motivation, approach, testing and limitations.

Do not combine unrelated changes. Do not commit generated data, large model files, private recordings or secrets.

## Scientific contributions

For experiments, document:
- Research question and hypothesis.
- Dataset source, version, license and access date.
- Inclusion/exclusion criteria and channel layout.
- Sampling rate, units, filters and preprocessing.
- Participant/session-aware train-validation-test split.
- Baselines, metrics, random seeds and software versions.
- Limitations, uncertainty and negative results.

Never describe a classifier as reading thoughts. EEG models estimate labels for constrained, trained tasks and may be unreliable.

## Commit and review expectations

Use clear commit messages. Be respectful in review. Explain technical disagreements with evidence. Maintainers may request changes, tests or clarification before merging.

By contributing, you agree that your contributions are provided under the repository's Apache-2.0 license, subject to its terms.
