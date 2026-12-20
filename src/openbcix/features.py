"""Band-power feature extraction from windowed EEG signals.

Frequency bands
---------------
The default bands use the following boundaries in hertz. These boundaries
are common conventions, not physiological constants. Other publications use
slightly different edges (for example alpha is sometimes defined as
8-12 Hz instead of 8-13 Hz), so always report the boundaries used.

==============  ============  ============
Band            Low (Hz)      High (Hz)
==============  ============  ============
delta           0.5           4.0
theta           4.0           8.0
alpha           8.0           13.0
beta            13.0          30.0
gamma           30.0          45.0
==============  ============  ============

Units
-----
This function is unit-agnostic: it assumes the input is in linear units
such as microvolts (uV), as used for the synthetic signals in this project,
and it reports power in the square of those units. With microvolt input,
absolute band power is in uV^2 (the power spectral density that is
integrated internally is in uV^2/Hz). Relative band power is a
dimensionless fraction: band power divided by the summed power of all
bands supplied to the call. Depending on the supplied band set, that
denominator is not necessarily the total power from 0 Hz to Nyquist.

Limitations
-----------
Band power is a summary of how signal variance is distributed across
frequencies in a window. It does not identify a thought, intention, or
mental state, and it is not a diagnosis. Scalp EEG mixes many sources, and
artifacts such as eye movements, muscle activity, movement, and line noise
can change band power in ways that have nothing to do with brain activity
of interest. This function performs no filtering, referencing, or artifact
rejection; the caller is responsible for preprocessing and for validating
that the input units, sampling rate, and channel layout are correct.

The estimate also assumes the signal is roughly stationary within each
segment. A tone exactly on a band edge is split between neighbouring
bands, tones leak into nearby frequencies because of the Hann window, and
the achievable frequency resolution is ``sampling_rate / nperseg``, so the
lowest bands need a long enough segment. A single segment gives a noisy
estimate for broadband real-world signals; averaging over several windows
or epochs, or passing a smaller ``nperseg`` for Welch averaging, reduces
that variance at the cost of frequency resolution.
"""

from collections.abc import Mapping
from itertools import pairwise

import numpy as np
from scipy.signal import welch

DEFAULT_BANDS: dict[str, tuple[float, float]] = {
    "delta": (0.5, 4.0),
    "theta": (4.0, 8.0),
    "alpha": (8.0, 13.0),
    "beta": (13.0, 30.0),
    "gamma": (30.0, 45.0),
}


def _validate_sampling_rate(sampling_rate: object) -> float:
    if isinstance(sampling_rate, bool) or not isinstance(
        sampling_rate, (int, float, np.integer, np.floating)
    ):
        raise TypeError("sampling_rate must be a real number")
    rate = float(sampling_rate)
    if not np.isfinite(rate) or rate <= 0:
        raise ValueError("sampling_rate must be positive and finite")
    return rate


def _validate_bands(
    bands: Mapping[str, tuple[float, float]] | None, sampling_rate: float
) -> dict[str, tuple[float, float]]:
    if bands is None:
        bands = DEFAULT_BANDS
    if not isinstance(bands, Mapping):
        raise TypeError("bands must be a mapping of band name to (low, high) in Hz")
    if not bands:
        raise ValueError("at least one frequency band is required")

    nyquist = sampling_rate / 2.0
    validated: dict[str, tuple[float, float]] = {}
    for name, bounds in bands.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("band names must be non-empty strings")
        if name in validated:
            raise ValueError(f"duplicate band name: {name!r}")
        try:
            low_raw, high_raw = bounds
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"band {name!r} must be a (low, high) pair in Hz"
            ) from exc
        for value in (low_raw, high_raw):
            if isinstance(value, bool) or not isinstance(
                value, (int, float, np.integer, np.floating)
            ):
                raise TypeError(f"band {name!r} bounds must be real numbers")
        low, high = float(low_raw), float(high_raw)
        if not (np.isfinite(low) and np.isfinite(high)):
            raise ValueError(f"band {name!r} bounds must be finite")
        if low < 0:
            raise ValueError(f"band {name!r} low bound must not be negative")
        if low >= high:
            raise ValueError(f"band {name!r} must satisfy low < high")
        if high > nyquist:
            raise ValueError(
                f"band {name!r} high bound ({high} Hz) exceeds Nyquist "
                f"frequency ({nyquist} Hz) for sampling_rate={sampling_rate} Hz"
            )
        validated[name] = (low, high)

    ordered = sorted(validated.items(), key=lambda item: item[1][0])
    for (prev_name, (_, prev_high)), (name, (low, _)) in pairwise(ordered):
        if low < prev_high:
            raise ValueError(
                f"bands {prev_name!r} and {name!r} overlap; "
                "bands must not overlap so that relative power is interpretable"
            )
    return validated


def _validate_data(data: object) -> np.ndarray:
    array = np.asarray(data)
    if array.dtype.kind not in "fiu":
        raise TypeError("data must be a real numeric array")
    array = array.astype(np.float64, copy=False)
    if array.ndim < 1:
        raise ValueError("data must be at least 1D: (samples,)")
    if array.size == 0:
        raise ValueError("data must not be empty")
    if not np.isfinite(array).all():
        raise ValueError("data must contain only finite values")
    return array


def band_power(
    data,
    sampling_rate,
    bands: Mapping[str, tuple[float, float]] | None = None,
    *,
    relative: bool = False,
    nperseg: int | None = None,
) -> dict[str, np.ndarray]:
    """Calculate absolute or relative band power for windowed signals.

    Parameters
    ----------
    data : array_like
        Real-valued signals with time on the last axis, shaped
        ``(samples,)``, ``(channels, samples)``, or
        ``(epochs, channels, samples)`` (any leading shape works).
        Values are assumed to be in linear units such as microvolts.
    sampling_rate : float
        Sampling rate in hertz. Must be positive and finite, and every
        band's high bound must not exceed the Nyquist frequency.
    bands : mapping of str to (low, high), optional
        Frequency bands in hertz. Defaults to :data:`DEFAULT_BANDS`
        (delta, theta, alpha, beta, gamma; see the module docstring).
        Bands must be non-empty, non-overlapping, and satisfy
        ``0 <= low < high``. Adjacent bands may share an edge value.
    relative : bool, default False
        If False, return absolute band power. If True, return each band's
        power divided by the summed power across all supplied bands.
    nperseg : int, optional
        Segment length in samples for Welch's method. Defaults to the
        full length of the last axis, i.e. one Hann-windowed segment per
        window supplied by the caller. Pass a smaller value to average
        over overlapping segments of a longer recording.

    Returns
    -------
    dict of str to numpy.ndarray
        Absolute band power in squared input units (for example uV^2), or
        dimensionless relative band power when ``relative=True``. Each
        value has shape ``data.shape[:-1]``; a 1D input gives 0-d values
        (use ``float(...)`` to get a scalar).

    Raises
    ------
    TypeError
        If ``sampling_rate``, ``data``, or a band bound has the wrong type.
    ValueError
        If the sampling rate is not positive and finite, the data are
        empty, non-finite, or shorter than 2 samples, a band is malformed,
        overlapping, or above the Nyquist frequency, a band contains fewer
        than two frequency bins at the chosen resolution, ``nperseg`` is
        out of range, or relative power is requested for a signal with
        zero total band power (for example a constant signal, whose power
        is removed by detrending).

    Notes
    -----
    The power spectral density is estimated with
    :func:`scipy.signal.welch` (Hann window, constant detrending per
    segment, density scaling) and integrated over each band with the
    trapezoidal rule. See the module docstring for band definitions,
    units, and limitations. Band power does not identify a thought or
    mental state; it is only a spectral summary of the supplied window.
    """
    rate = _validate_sampling_rate(sampling_rate)
    if not isinstance(relative, (bool, np.bool_)):
        raise TypeError("relative must be a bool")
    validated_bands = _validate_bands(bands, rate)
    signals = _validate_data(data)
    n_samples = signals.shape[-1]
    if n_samples < 2:
        raise ValueError("data must contain at least 2 samples on the last axis")

    if nperseg is None:
        segment_length = n_samples
    else:
        if isinstance(nperseg, bool) or not isinstance(nperseg, (int, np.integer)):
            raise TypeError("nperseg must be an integer or None")
        segment_length = int(nperseg)
        if segment_length < 2 or segment_length > n_samples:
            raise ValueError(
                "nperseg must satisfy 2 <= nperseg <= number of samples "
                f"({n_samples})"
            )

    noverlap = 0 if segment_length == n_samples else segment_length // 2
    frequencies, psd = welch(
        signals,
        fs=rate,
        window="hann",
        nperseg=segment_length,
        noverlap=noverlap,
        detrend="constant",
        scaling="density",
        axis=-1,
    )

    absolute: dict[str, np.ndarray] = {}
    for name, (low, high) in validated_bands.items():
        mask = (frequencies >= low) & (frequencies <= high)
        if int(mask.sum()) < 2:
            resolution = rate / segment_length
            raise ValueError(
                f"band {name!r} ({low}-{high} Hz) contains fewer than 2 "
                f"frequency bins at a resolution of {resolution} Hz "
                "(sampling_rate / nperseg); increase nperseg or the "
                "signal length"
            )
        band_freqs = frequencies[mask]
        band_psd = psd[..., mask]
        widths = np.diff(band_freqs)
        power = np.sum(
            0.5 * (band_psd[..., 1:] + band_psd[..., :-1]) * widths, axis=-1
        )
        absolute[name] = np.asarray(power, dtype=np.float64)

    if not relative:
        return absolute

    total = np.sum(np.stack(list(absolute.values()), axis=0), axis=0)
    if np.any(total <= 0):
        raise ValueError(
            "relative band power is undefined when total band power is zero "
            "(for example a constant signal after detrending)"
        )
    return {name: power / total for name, power in absolute.items()}
