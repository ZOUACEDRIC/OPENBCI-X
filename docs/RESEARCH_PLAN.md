# Initial Research Plan

## Research question

Can a reproducible software pipeline be built to generate, inspect and evaluate EEG-like signals for BCI software development, and later be adapted to appropriately sourced real EEG data?

## Phase 1: software plumbing

Use the repository's synthetic generator to validate channel shapes, sampling metadata, deterministic seeds, file export and visualization. Synthetic data is not evidence of physiological validity or BCI performance.

## Phase 2: signal processing

Implement documented band-pass/notch filtering, epoching, artifact demonstrations and spectral features. Preserve units, channel names, sampling rate and event labels. Include tests for edge cases and filter behaviour.

## Phase 3: public data

Before importing a dataset, document its scientific citation, source URL, version, license/terms, permitted use, channel montage, sampling rate, event annotations and any restrictions. Do not redistribute datasets unless the license explicitly permits it.

## Phase 4: baseline models

Start with transparent baselines such as LDA and CSP where appropriate. Evaluate with participant/session-aware splits, report balanced accuracy, F1, confusion matrices and uncertainty. Compare against chance and simple baselines. Do not tune against the test set.

## Reproducibility checklist

- [ ] Dataset citation, version and license recorded
- [ ] Preprocessing pipeline and parameters saved
- [ ] Participant/session split documented
- [ ] Random seeds and software versions recorded
- [ ] Baselines and metrics reported
- [ ] Limitations and negative results included
- [ ] No personal or identifiable recordings committed
