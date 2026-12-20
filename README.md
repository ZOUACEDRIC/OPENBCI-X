# OPENBCI-X

**Open-source EEG, brain-computer interface (BCI), AI and robotics research.**

[![Tests](https://github.com/ZOUACEDRIC/OPENBCI-X/actions/workflows/tests.yml/badge.svg)](https://github.com/ZOUACEDRIC/OPENBCI-X/actions/workflows/tests.yml) [![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE) [![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

OPENBCI-X is an independent, community-driven educational and research project exploring non-invasive EEG acquisition, signal processing, machine learning and safe control of external devices.

> OPENBCI-X is not affiliated with, endorsed by, or a reproduction of Neuralink. It does not develop human implants, diagnose medical conditions, or claim to read arbitrary thoughts.

## Mission

Make BCI experimentation more accessible through reproducible experiments, modular software, transparent evaluation and welcoming collaboration.

## Current status

**Early research / prototype stage.** The first milestone is a software-only EEG simulator and reproducible signal-processing workflow. No physical EEG hardware is required for the initial milestone.

### Planned capabilities

- Eight-channel synthetic EEG generation for software development.
- Signal visualization, filtering and feature extraction.
- Public-dataset research with documented provenance and licenses.
- Carefully evaluated motor-imagery classification experiments.
- Optional integration with supported, commercially available EEG hardware.
- Safe, permissioned interfaces to computer simulations, robotics and low-voltage IoT demos.

No performance claims are made until experiments are implemented and independently reproducible.

## Quick start

Requires Python 3.11 or newer.

```bash
git clone https://github.com/ZOUACEDRIC/OPENBCI-X.git
cd OPENBCI-X
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python examples/generate_synthetic_eeg.py
pytest
```

The example writes a synthetic CSV file to `data/generated/`. These are simulated signals, not human recordings.

## Visualizing synthetic EEG

`examples/plot_synthetic_eeg.py` plots each of the eight synthetic channels on its own labelled axis (channel name and microvolts on the vertical axis, time in seconds on the horizontal axis). The finished figure is clearly titled as synthetic EEG and states that the signals are not human recordings.

Matplotlib is an optional dependency, provided by the `analysis` extra in `pyproject.toml`. Install it before plotting:

```bash
python -m pip install -e ".[analysis]"   # or: python -m pip install matplotlib
```

Then plot a fresh synthetic recording, or a CSV written by the generator example. Paths are command-line options with relative defaults, so nothing is hard-coded to a specific machine:

```bash
# Generate a recording and plot it (writes data/generated/synthetic_eeg.png):
python examples/plot_synthetic_eeg.py

# Plot a CSV produced earlier by examples/generate_synthetic_eeg.py:
python examples/plot_synthetic_eeg.py \
  --input data/generated/synthetic_eeg.csv \
  --output data/generated/my_plot.png

# Open the plot in a window instead of (or in addition to) saving a PNG:
python examples/plot_synthetic_eeg.py --show

# See all options:
python examples/plot_synthetic_eeg.py --help
```

When `--input` is not given, `--duration-seconds`, `--sampling-rate` and `--seed` control the generated recording (defaults: 12 seconds, 250 Hz, seed 42).

## Repository map

```text
src/openbcix/       Core Python package and synthetic EEG generator
examples/           Runnable examples
tests/              Automated tests
docs/               Architecture, safety and research notes
.github/            Issue and pull-request templates, CI
```

## Research principles

1. **Non-invasive first.** This project is limited to scalp EEG and public or properly consented datasets.
2. **Safety before actuation.** Early device integrations use simulation or low-voltage demonstrations, with explicit authorization and emergency stop.
3. **Reproducibility.** Record dataset provenance, preprocessing, participant/session splits, random seeds and model versions.
4. **Honest evaluation.** Report balanced accuracy, F1, confusion matrices and held-out-session performance where possible. Avoid data leakage.
5. **Privacy by design.** Do not commit identifiable EEG, personal information, credentials or private participant data.
6. **Open collaboration.** Welcome beginners, students, engineers and researchers.

## Join the community

New here? [Introduce yourself in the welcome issue](https://github.com/ZOUACEDRIC/OPENBCI-X/issues/5). Browse [open contribution tasks](https://github.com/ZOUACEDRIC/OPENBCI-X/issues) and help shape the project. Beginners are welcome.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md), our [Code of Conduct](CODE_OF_CONDUCT.md), and the [Roadmap](ROADMAP.md). Look for issues labelled `good first issue` or `help wanted`, or open a discussion to propose research.

## Safety and scope

OPENBCI-X is an educational research project, not a medical device. Do not use it to diagnose, treat, monitor or make decisions about a person's health. No invasive implantation, DIY neural stimulation, or direct electrical connection to a person from mains-powered equipment is within project scope. Human-subject research requires appropriate ethics review, informed consent and qualified supervision.

See [docs/SAFETY.md](docs/SAFETY.md).

## License

Code is released under the Apache License 2.0. See [LICENSE](LICENSE). Research datasets and third-party resources retain their own licenses and terms.
