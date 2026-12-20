"""Synthetic signal-quality checks and common artefact illustrations.

Everything in this module is synthetic and educational. The injected
artefacts (clipping, line-noise-like interference and brief transients) are
deliberately simple illustrations of how such problems can look in a trace.
They are not models of real physiology, not measurements from hardware, and
not clinical thresholds. Metric levels and thresholds used by the
demonstration are example values chosen so the effects are visible;
callers analysing real data must choose and justify their own criteria.
"""

from dataclasses import dataclass

import numpy as np

from openbcix.simulator import generate_synthetic_eeg


def _as_1d_float_array(signal: np.ndarray, name: str = "signal") -> np.ndarray:
    arr = np.asarray(signal, dtype=np.float64)
    if arr.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional, got shape {arr.shape}")
    if arr.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite values")
    return arr


def _validate_positive_finite(value: float, name: str) -> float:
    value = float(value)
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return value


def _validate_sampling_rate(sampling_rate: float) -> float:
    return _validate_positive_finite(sampling_rate, "sampling_rate")


# ---------------------------------------------------------------------------
# Synthetic artefact injection
# ---------------------------------------------------------------------------


def add_clipping(signal: np.ndarray, clip_level: float) -> np.ndarray:
    """Return a copy of ``signal`` hard-clipped to ``+/-clip_level``.

    Samples beyond the level form flat tops at the limit, as simplified
    here. Real saturation behaviour depends on the acquisition chain.
    """
    arr = _as_1d_float_array(signal)
    level = _validate_positive_finite(clip_level, "clip_level")
    return np.clip(arr, -level, level)


def add_line_noise(
    signal: np.ndarray,
    sampling_rate: float,
    frequency: float = 50.0,
    amplitude: float = 5.0,
    phase: float = 0.0,
) -> np.ndarray:
    """Return a copy of ``signal`` plus a pure sine at ``frequency`` Hz.

    This is line-noise-like interference only: a single steady sinusoid,
    with no harmonics, drift or coupling variation. Regions using 60 Hz
    mains should pass ``frequency=60.0``.
    """
    arr = _as_1d_float_array(signal)
    rate = _validate_sampling_rate(sampling_rate)
    frequency = _validate_positive_finite(frequency, "frequency")
    if frequency >= rate / 2:
        raise ValueError("frequency must be below the Nyquist frequency")
    amplitude = float(amplitude)
    if not np.isfinite(amplitude) or amplitude < 0:
        raise ValueError("amplitude must be a non-negative finite number")
    phase = float(phase)
    if not np.isfinite(phase):
        raise ValueError("phase must be finite")
    times = np.arange(arr.size, dtype=float) / rate
    interference = amplitude * np.sin(2 * np.pi * frequency * times + phase)
    return arr + interference


def add_transient(
    signal: np.ndarray,
    sampling_rate: float,
    start_seconds: float,
    duration_seconds: float,
    amplitude: float,
) -> np.ndarray:
    """Return a copy of ``signal`` with one brief half-sine transient added.

    The bump rises smoothly from zero, peaks near the window centre at
    ``amplitude`` (which may be negative for a downward deflection), and
    returns to zero. It is a shape illustration, not a model of a blink,
    muscle burst, electrode pop or any other real event.
    """
    arr = _as_1d_float_array(signal).copy()
    rate = _validate_sampling_rate(sampling_rate)
    start = float(start_seconds)
    duration = _validate_positive_finite(duration_seconds, "duration_seconds")
    amplitude = float(amplitude)
    if not np.isfinite(amplitude):
        raise ValueError("amplitude must be finite")
    if not np.isfinite(start) or start < 0:
        raise ValueError("start_seconds must be a non-negative finite number")

    start_index = round(start * rate)
    end_index = round((start + duration) * rate)
    if end_index <= start_index:
        raise ValueError("duration_seconds is too short for one sample interval")
    if end_index > arr.size:
        raise ValueError("transient window extends beyond the end of the signal")

    offsets = np.arange(end_index - start_index, dtype=float)
    envelope = np.sin(np.pi * offsets / (end_index - start_index))
    arr[start_index:end_index] += amplitude * envelope
    return arr


# ---------------------------------------------------------------------------
# Quality metrics (single channel, one-dimensional signals)
# ---------------------------------------------------------------------------


def rms(signal: np.ndarray) -> float:
    """Return the root-mean-square amplitude of a one-dimensional signal."""
    arr = _as_1d_float_array(signal)
    return float(np.sqrt(np.mean(arr**2)))


def clipping_fraction(
    signal: np.ndarray,
    clip_level: float | None = None,
    *,
    tolerance: float = 1e-9,
) -> float:
    """Return the fraction of samples at (or beyond) the clipping level.

    If ``clip_level`` is omitted, the largest absolute sample is used as
    the level. A clean smooth peak then also scores a small non-zero
    fraction, while hard-clipped flat tops score much higher. Pass the
    known acquisition limit yourself when one is available.
    """
    arr = _as_1d_float_array(signal)
    tolerance = float(tolerance)
    if not np.isfinite(tolerance) or not 0.0 <= tolerance < 1.0:
        raise ValueError("tolerance must be in the range [0, 1)")
    if clip_level is None:
        level = float(np.max(np.abs(arr)))
        if level == 0.0:
            return 0.0
    else:
        level = _validate_positive_finite(clip_level, "clip_level")
    threshold = level * (1.0 - tolerance)
    return float(np.mean(np.abs(arr) >= threshold))


def line_noise_ratio(
    signal: np.ndarray,
    sampling_rate: float,
    line_frequency: float = 50.0,
    bandwidth: float = 2.0,
) -> float:
    """Return band power near ``line_frequency`` as a share of total power.

    Power is estimated from a Hann-windowed real FFT of the demeaned
    signal. Zero (flat) signals score 0.0. The result depends on the
    chosen frequency and bandwidth; it is a descriptive statistic, not a
    pass/fail criterion.
    """
    arr = _as_1d_float_array(signal)
    rate = _validate_sampling_rate(sampling_rate)
    line_frequency = _validate_positive_finite(line_frequency, "line_frequency")
    bandwidth = _validate_positive_finite(bandwidth, "bandwidth")
    low = line_frequency - bandwidth / 2
    high = line_frequency + bandwidth / 2
    if low < 0 or high > rate / 2:
        raise ValueError("line-frequency band must lie within [0, Nyquist]")

    windowed = (arr - np.mean(arr)) * np.hanning(arr.size)
    power = np.abs(np.fft.rfft(windowed)) ** 2
    if power.size <= 1:
        return 0.0
    total = float(np.sum(power[1:]))  # exclude DC
    if total == 0.0:
        return 0.0
    frequencies = np.fft.rfftfreq(arr.size, d=1.0 / rate)
    in_band = (frequencies >= low) & (frequencies <= high)
    return float(np.sum(power[in_band]) / total)


def _validate_threshold(threshold: float) -> float:
    return _validate_positive_finite(threshold, "threshold")


def transient_fraction(signal: np.ndarray, threshold: float) -> float:
    """Return the fraction of samples with ``abs(signal) >= threshold``.

    The threshold is supplied by the caller. Values used in the
    demonstration are illustrative example levels in synthetic-signal
    units, not clinical or hardware limits.
    """
    arr = _as_1d_float_array(signal)
    limit = _validate_threshold(threshold)
    return float(np.mean(np.abs(arr) >= limit))


def count_transients(signal: np.ndarray, threshold: float) -> int:
    """Count contiguous runs of samples at or above ``threshold``.

    Each run counts as one transient event, regardless of its length.
    Brief dips below the threshold inside one real event would split it
    into several counts, so treat the result as a rough teaching metric.
    """
    arr = _as_1d_float_array(signal)
    limit = _validate_threshold(threshold)
    above = np.abs(arr) >= limit
    starts = above.copy()
    starts[1:] &= ~above[:-1]
    return int(np.sum(starts))


@dataclass(frozen=True)
class SignalQualityReport:
    """Descriptive quality metrics for one one-dimensional signal."""

    clipping_fraction: float
    line_noise_ratio: float
    rms: float
    max_abs_amplitude: float
    crest_factor: float
    # None when no transient_threshold was supplied (metric not assessed).
    transient_count: int | None
    transient_fraction: float | None


def signal_quality_report(
    signal: np.ndarray,
    sampling_rate: float,
    *,
    clip_level: float | None = None,
    line_frequency: float = 50.0,
    line_bandwidth: float = 2.0,
    transient_threshold: float | None = None,
) -> SignalQualityReport:
    """Compute the descriptive metrics in :class:`SignalQualityReport`.

    No pass/fail judgement is made. In particular, no clinical threshold
    is applied: transient counts are only assessed when the caller
    supplies ``transient_threshold``.
    """
    arr = _as_1d_float_array(signal)
    signal_rms = rms(arr)
    max_abs = float(np.max(np.abs(arr)))
    if transient_threshold is None:
        count: int | None = None
        fraction: float | None = None
    else:
        count = count_transients(arr, transient_threshold)
        fraction = transient_fraction(arr, transient_threshold)
    return SignalQualityReport(
        clipping_fraction=clipping_fraction(arr, clip_level),
        line_noise_ratio=line_noise_ratio(arr, sampling_rate, line_frequency, line_bandwidth),
        rms=signal_rms,
        max_abs_amplitude=max_abs,
        crest_factor=max_abs / signal_rms if signal_rms > 0 else 0.0,
        transient_count=count,
        transient_fraction=fraction,
    )


# ---------------------------------------------------------------------------
# Labelled synthetic demonstration
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ArtifactDemo:
    """One clean synthetic channel and three artefact-corrupted variants.

    All arrays share the sampling rate and length. Levels such as
    ``clip_level`` and ``transient_threshold`` are illustrative example
    values for the synthetic signals, not clinical thresholds.
    """

    sampling_rate: int
    channel_name: str
    clean: np.ndarray
    clipped: np.ndarray
    line_noise: np.ndarray
    transient: np.ndarray
    clip_level: float
    line_frequency: float
    line_amplitude: float
    transient_amplitude: float
    transient_duration_seconds: float
    transient_starts_seconds: tuple[float, ...]
    transient_threshold: float


def make_artifact_demo(
    duration_seconds: float = 8.0,
    sampling_rate: int = 250,
    seed: int = 42,
    channel: str = "Cz",
    *,
    clip_level: float = 8.0,
    line_frequency: float = 50.0,
    line_amplitude: float = 8.0,
    transient_amplitude: float = 40.0,
    transient_duration_seconds: float = 0.3,
    transient_starts_seconds: tuple[float, ...] = (2.0, 5.0),
    transient_threshold: float = 25.0,
) -> ArtifactDemo:
    """Build labelled synthetic variants from one simulator channel.

    The ``clean`` channel comes from
    :func:`openbcix.simulator.generate_synthetic_eeg`; each other variant
    is that same channel with exactly one synthetic artefact added. The
    default levels (microvolt-scale numbers chosen against the synthetic
    signal) exist only to make the effects visible in the example. They
    must not be reused as acceptance criteria for real recordings.
    """
    limit = _validate_positive_finite(transient_threshold, "transient_threshold")
    recording = generate_synthetic_eeg(
        duration_seconds=duration_seconds,
        sampling_rate=sampling_rate,
        seed=seed,
    )
    if channel not in recording.channel_names:
        raise ValueError(
            f"channel {channel!r} is not one of the generated channels {recording.channel_names}"
        )
    clean = np.array(recording.data[recording.channel_names.index(channel)], dtype=np.float64)

    # Validate the level/frequency parameters through the helpers below.
    clipped = add_clipping(clean, clip_level)
    line_noise = add_line_noise(clean, recording.sampling_rate, line_frequency, line_amplitude)
    with_transients = clean
    for start in transient_starts_seconds:
        with_transients = add_transient(
            with_transients,
            recording.sampling_rate,
            start,
            transient_duration_seconds,
            transient_amplitude,
        )

    return ArtifactDemo(
        sampling_rate=recording.sampling_rate,
        channel_name=channel,
        clean=clean,
        clipped=clipped,
        line_noise=line_noise,
        transient=with_transients,
        clip_level=float(clip_level),
        line_frequency=float(line_frequency),
        line_amplitude=float(line_amplitude),
        transient_amplitude=float(transient_amplitude),
        transient_duration_seconds=float(transient_duration_seconds),
        transient_starts_seconds=tuple(float(s) for s in transient_starts_seconds),
        transient_threshold=limit,
    )
