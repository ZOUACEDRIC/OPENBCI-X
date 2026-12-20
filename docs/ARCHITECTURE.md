# Architecture

## Initial software pipeline

```text
Synthetic EEG / approved public dataset / supported EEG board
                         |
                  Acquisition adapter
                         |
               Signal validation & metadata
                         |
              Filtering / epoching / QC
                         |
                 Feature extraction
                         |
             Baseline ML and evaluation
                         |
               Confidence-aware output
                         |
       Simulation first; safe device adapter later
```

## Design boundaries

- Acquisition adapters must declare sampling rate, channel names, units and source.
- Processing functions should be deterministic where practical and preserve metadata.
- Models must expose training provenance and evaluation metrics.
- Predictions are estimates for constrained experimental labels, not decoded thoughts.
- Device commands are separate from model inference and require authorization, validation and a fail-safe state.

## Initial synthetic generator

`src/openbcix/simulator.py` creates eight illustrative channels at 250 Hz. It produces alternating rest/left-proxy/rest/right-proxy epochs. This deliberately simple generator tests software plumbing only. It is not a realistic brain model and cannot establish real-world BCI performance.

## Band-power features

`src/openbcix/features.py` provides `band_power`, which estimates absolute
or relative band power from windowed signals with Welch's method
(`scipy.signal.welch`, Hann window) and integrates the power spectral
density over each band. Input is assumed to be in linear units such as
microvolts, so absolute power is reported in squared input units
(for example uV^2) and relative power is a dimensionless fraction of the
summed power across the supplied bands.

Default bands (Hz), following common conventions that vary between
publications: delta 0.5-4, theta 4-8, alpha 8-13, beta 13-30,
gamma 30-45. Always report the boundaries used. See the module docstring
in `src/openbcix/features.py` for the full band and unit definitions,
input validation rules, and limitations.

Band power is only a spectral summary of a window. It does not identify
a thought, intention, or mental state, and it is not a diagnosis.
Artifacts such as eye movements, muscle activity, and line noise can
change band power, so preprocessing and artifact handling remain the
caller's responsibility.
