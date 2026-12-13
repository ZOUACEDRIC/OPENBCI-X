# OPENBCI-X Roadmap

This roadmap is aspirational and will change as contributors review feasibility and evidence. Items are not complete until merged, tested and documented.

## M0 — Project foundation
- [x] Public repository and initial project documentation
- [x] Contribution, conduct and security policies
- [ ] Establish issue labels and community discussions
- [ ] Add continuous integration

## M1 — Software-only EEG laboratory
- [ ] Deterministic synthetic multichannel EEG generator
- [ ] Export generated signals and metadata
- [ ] Visualization example
- [ ] Basic filtering and artifact demonstration
- [ ] Reproducible tests and tutorial

## M2 — Signal processing
- [ ] Band-power feature extraction
- [ ] Epoching and event metadata
- [ ] Baseline comparisons and quality checks
- [ ] MNE-Python integration

## M3 — Responsible ML experiments
- [ ] Public dataset ingestion with license/provenance checks
- [ ] Participant/session-aware evaluation
- [ ] LDA and CSP baseline
- [ ] Metrics, confusion matrices and model cards
- [ ] Independent reproduction of results

## M4 — Optional hardware integration
- [ ] Select supported, commercially available EEG hardware
- [ ] Hardware abstraction through BrainFlow where supported
- [ ] Validate signal units, sampling rate and channel mapping
- [ ] Document manufacturer safety requirements

## M5 — Safe demonstrations
- [ ] Offline command simulator
- [ ] Confidence threshold and neutral/fail-safe state
- [ ] Explicit user confirmation for commands
- [ ] Low-voltage LED or tabletop robot demonstration
- [ ] Emergency stop and hardware interlock tests

## Out of scope

Human implants, invasive procedures, DIY electrical brain stimulation, diagnosis or treatment claims, and autonomous control of dangerous equipment are outside this project's scope.
