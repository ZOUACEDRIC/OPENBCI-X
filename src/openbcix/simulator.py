"""Deterministic synthetic EEG generator for software development and tests.

Synthetic output is illustrative only; it is not physiological ground truth
and must never be presented as human EEG or used to validate clinical claims.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


DEFAULT_CHANNELS = ("F3", "F4", "C3", "C4", "Cz", "P3", "P4", "Oz")


@dataclass(frozen=True)
class SyntheticEEG:
    """A synthetic multichannel EEG recording."""

    data: np.ndarray  # shape: (channels, samples), units: microvolts
    sampling_rate: int
    channel_names: tuple[str, ...]
    labels: np.ndarray  # one label per sample

    @property
    def times(self) -> np.ndarray:
        """Return sample times in seconds."""
        return np.arange(self.data.shape[1], dtype=float) / self.sampling_rate


def generate_synthetic_eeg(
    duration_seconds: float = 12.0,
    sampling_rate: int = 250,
    channel_names: tuple[str, ...] = DEFAULT_CHANNELS,
    seed: int = 42,
) -> SyntheticEEG:
    """Generate reproducible illustrative signals with rest/left/right epochs.

    Labels: 0=rest, 1=left-imagery proxy, 2=right-imagery proxy.
    The class-dependent modulation is deliberately simple and artificial.
    """
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be positive")
    if sampling_rate < 100:
        raise ValueError("sampling_rate must be at least 100 Hz")
    if not channel_names:
        raise ValueError("at least one channel is required")

    rng = np.random.default_rng(seed)
    n_samples = int(round(duration_seconds * sampling_rate))
    times = np.arange(n_samples, dtype=float) / sampling_rate
    labels = np.zeros(n_samples, dtype=np.int64)
    epoch_seconds = 2.0
    epoch_index = np.floor(times / epoch_seconds).astype(int)
    # Alternate rest, left, rest, right; repeat.
    pattern = np.array([0, 1, 0, 2], dtype=np.int64)
    labels[:] = pattern[epoch_index % len(pattern)]

    data = np.empty((len(channel_names), n_samples), dtype=np.float64)
    for channel_index, channel in enumerate(channel_names):
        phase = rng.uniform(0, 2 * np.pi)
        alpha = (7.0 + 1.2 * rng.random()) * np.sin(
            2 * np.pi * 10.0 * times + phase
        )
        beta = 2.0 * np.sin(2 * np.pi * 20.0 * times + phase / 2)
        drift = 0.8 * np.sin(2 * np.pi * 0.4 * times + phase)
        noise = rng.normal(0.0, 1.5, n_samples)

        # Artificial sensorimotor alpha attenuation to make a test signal.
        attenuation = np.ones(n_samples)
        if channel.upper() == "C3":
            attenuation[labels == 1] = 0.45
        elif channel.upper() == "C4":
            attenuation[labels == 2] = 0.45
        data[channel_index] = (
            attenuation * alpha + beta + drift + noise
        )

    return SyntheticEEG(
        data=data,
        sampling_rate=sampling_rate,
        channel_names=tuple(channel_names),
        labels=labels,
    )
