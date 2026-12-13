# Synthetic EEG Visualization Lab

This is the first OPENBCI-X hands-on signal-visualization exercise. It uses the
built-in deterministic simulator so contributors can test plotting and data
handling without recording a person.

## Setup

From the repository root:

```bash
python -m pip install -e ".[analysis]"
```

## Generate and visualize

```bash
python examples/generate_synthetic_eeg.py
python examples/visualize_synthetic_eeg.py
```

The CSV and PNG are written under `data/generated/`. Generated data is ignored
by Git so recordings and outputs are not accidentally committed.

## What the plot shows

- Eight illustrative channels (F3, F4, C3, C4, Cz, P3, P4, Oz).
- Time-series voltage traces in arbitrary simulated microvolt-like units.
- Artificial labels: 0 = rest, 1 = left-imagery proxy, 2 = right-imagery proxy.
- A deliberately simple amplitude modulation at C3/C4 to exercise plotting.

## Scientific and safety limitations

These waveforms are computer-generated, not physiological measurements. The
labels are programmed test conditions, not decoded mental states. This example
does not demonstrate thought reading, BCI accuracy, diagnosis, or treatment.
Do not use it to make claims about human brain activity or device performance.

When real EEG is introduced, it must be collected non-invasively with informed
consent and appropriate supervision, with provenance, licensing, privacy, and
research-ethics requirements documented. Never commit identifiable or private
EEG data.
