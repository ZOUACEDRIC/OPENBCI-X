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
