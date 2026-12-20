# Signal quality and synthetic artefacts

`src/openbcix/signal_quality.py` and `examples/signal_quality_demo.py` provide a labelled synthetic demonstration of three common EEG problems: clipping, line-noise-like interference and brief transient artefacts. The demonstration starts from one channel of the synthetic generator in `src/openbcix/simulator.py` and adds exactly one artefact to each variant, so the effect of each problem on the metrics can be seen in isolation.

Run it with:

```bash
python examples/signal_quality_demo.py
```

## Synthetic artefacts are educational illustrations, not clinical thresholds

All signals in this demonstration are generated in software. No human EEG, no hardware recording and no physiological model is involved. The injected levels (a clip level of 8 units, 8 units of 50 Hz interference, transients of 40 units, and an example transient threshold of 25 units, in the synthetic signal's units) were chosen only so the effects are visible in the printed table. They are not clinical thresholds, not hardware specifications and not acceptance criteria for real data. Anyone analysing real recordings must choose criteria appropriate to their equipment, montage and research question, and state them explicitly.

## Artefacts demonstrated

Clipping (`add_clipping`) hard-limits the signal at a fixed level, producing flat tops where the trace reaches the limit. Real saturation depends on amplifier and converter behaviour, so the sharp flat top here is a simplification.

Line-noise-like interference (`add_line_noise`) adds one steady sine wave, at 50 Hz by default. Mains interference in real recordings can include harmonics, amplitude variation and coupling that changes with movement and impedance. Pass `frequency=60.0` for regions using 60 Hz mains; the simplification is otherwise the same.

Transient artefacts (`add_transient`) add a brief half-sine bump with a smooth rise and fall. Real events such as blinks, muscle activity or electrode pops have different shapes, durations and spatial patterns across channels. The bump here only illustrates a short-lived excursion.

## Quality metrics

Metrics operate on one channel at a time (a one-dimensional array). The example applies them per variant; multichannel recordings should be assessed channel by channel.

- `clipping_fraction` is the fraction of samples at or beyond a clipping level. When no level is supplied, the largest absolute sample is used, so a smooth clean peak scores near zero while flat clipped tops score much higher.
- `line_noise_ratio` is the share of total signal power (Hann-windowed FFT, excluding DC) inside a band around the line frequency, 2 Hz wide by default.
- `transient_fraction` and `count_transients` use a caller-supplied threshold. The count treats each contiguous run above the threshold as one event.
- `rms`, `max_abs_amplitude` and `crest_factor` (peak divided by RMS) describe overall level and how peaky the trace is. Brief transients raise the crest factor even when RMS changes little.

`signal_quality_report` bundles these values without making any pass or fail judgement. When no transient threshold is supplied, the transient fields stay unset (`None`) rather than silently assuming a value.

With the default seed, the example reports approximately:

| Variant | Clip fraction | Line-noise ratio | RMS | Max abs. | Crest factor | Transients |
| --- | --- | --- | --- | --- | --- | --- |
| clean | 0.0005 | 0.0020 | 5.70 | 12.81 | 2.25 | 0 |
| clipped | 0.1655 | 0.0018 | 5.38 | 8.00 | 1.49 | 0 |
| line-noise | 0.0005 | 0.4922 | 7.98 | 20.41 | 2.56 | 0 |
| transient | 0.0005 | 0.0006 | 9.68 | 46.81 | 4.84 | 2 |

Each artefact moves mainly its own metric, which is the point of the exercise. Artefacts do interact in real data: for example, clipping a trace that also contains transients caps the transient peaks, and strong line noise changes RMS and the apparent peak. The variants here keep artefacts separate so each effect stays readable.

## Limitations

- The underlying signal is a simple synthetic mixture (alpha and beta-like sinusoids plus Gaussian noise and slow drift). It has no volume conduction, no real brain activity and no measurement chain behind it.
- Artefact shapes are deliberately naive: hard clipping only, a single pure line sine with no harmonics or drift, and half-sine transients with no physiological morphology.
- Metrics are descriptive and threshold-dependent. `count_transients` can split one real event into several counts if the signal dips below the threshold mid-event, and `clipping_fraction` with an inferred level only detects samples at the observed peak.
- No correction is demonstrated. Filtering, notch filtering, epoch rejection and artefact correction methods are separate steps and need their own validation on appropriately sourced data.
- Passing these checks on synthetic data says nothing about the quality of any real recording, and failing them in real data is a prompt for inspection, not a diagnosis of the recording or the person.

See `docs/SAFETY.md` for the project scope that applies to any real EEG work.
