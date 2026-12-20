import numpy as np
import pytest

from openbcix.features import DEFAULT_BANDS, band_power
from openbcix.simulator import generate_synthetic_eeg

FS = 250
DURATION = 4.0


def sinusoid(frequency_hz, amplitude=10.0, fs=FS, duration=DURATION):
    times = np.arange(int(duration * fs)) / fs
    return amplitude * np.sin(2 * np.pi * frequency_hz * times)


def test_default_bands_are_documented_conventions():
    assert DEFAULT_BANDS == {
        "delta": (0.5, 4.0),
        "theta": (4.0, 8.0),
        "alpha": (8.0, 13.0),
        "beta": (13.0, 30.0),
        "gamma": (30.0, 45.0),
    }


@pytest.mark.parametrize(
    ("frequency_hz", "expected_band"),
    [(2.0, "delta"), (6.0, "theta"), (10.0, "alpha"), (20.0, "beta"), (40.0, "gamma")],
)
def test_pure_sinusoid_dominates_its_band(frequency_hz, expected_band):
    # A sinusoid of amplitude A has variance (hence total power) A**2 / 2.
    signal = sinusoid(frequency_hz, amplitude=10.0)
    powers = band_power(signal, FS)
    relative = band_power(signal, FS, relative=True)

    assert float(powers[expected_band]) == pytest.approx(50.0, rel=0.05)
    assert float(relative[expected_band]) > 0.9
    assert sum(float(value) for value in relative.values()) == pytest.approx(1.0)
    for band, value in relative.items():
        if band != expected_band:
            assert float(value) < 0.05


def test_mixed_sinusoids_recover_known_power_ratio():
    # 10 uV at 10 Hz gives 50 uV^2; 5 uV at 20 Hz gives 12.5 uV^2.
    signal = sinusoid(10.0, amplitude=10.0) + sinusoid(20.0, amplitude=5.0)
    powers = band_power(signal, FS)
    relative = band_power(signal, FS, relative=True)

    assert float(powers["alpha"]) == pytest.approx(50.0, rel=0.05)
    assert float(powers["beta"]) == pytest.approx(12.5, rel=0.05)
    assert float(relative["alpha"]) == pytest.approx(0.8, abs=0.05)
    assert float(relative["beta"]) == pytest.approx(0.2, abs=0.05)


def test_multichannel_and_epoch_shapes_are_preserved():
    alpha_signal = sinusoid(10.0)
    beta_signal = sinusoid(20.0)
    channels = np.stack([alpha_signal, beta_signal])

    powers = band_power(channels, FS)
    assert powers["alpha"].shape == (2,)
    assert powers["alpha"][0] > powers["alpha"][1] * 100
    assert powers["beta"][1] > powers["beta"][0] * 100

    epochs = np.stack([channels, channels, channels])
    epoch_powers = band_power(epochs, FS)
    assert epoch_powers["alpha"].shape == (3, 2)
    np.testing.assert_allclose(epoch_powers["alpha"][0], powers["alpha"])


def test_custom_bands():
    bands = {"slow": (1.0, 4.0), "fast": (8.0, 13.0)}
    signal = sinusoid(10.0)
    relative = band_power(signal, FS, bands=bands, relative=True)

    assert set(relative) == {"slow", "fast"}
    assert float(relative["fast"]) > 0.9
    assert float(relative["slow"]) + float(relative["fast"]) == pytest.approx(1.0)


def test_nperseg_enables_welch_averaging_on_longer_signal():
    signal = sinusoid(10.0, duration=8.0)
    powers = band_power(signal, FS, nperseg=250)
    assert float(powers["alpha"]) == pytest.approx(50.0, rel=0.1)


def test_zero_signal_absolute_power_is_zero_and_relative_is_undefined():
    powers = band_power(np.zeros(1000), FS)
    assert all(float(value) == 0.0 for value in powers.values())
    with pytest.raises(ValueError, match="zero"):
        band_power(np.zeros(1000), FS, relative=True)


@pytest.mark.parametrize("sampling_rate", [0, -250, float("nan"), float("inf")])
def test_non_positive_or_nonfinite_sampling_rate_rejected(sampling_rate):
    with pytest.raises(ValueError):
        band_power(sinusoid(10.0), sampling_rate)


@pytest.mark.parametrize("sampling_rate", ["250", None, True, [250]])
def test_non_numeric_sampling_rate_rejected(sampling_rate):
    with pytest.raises(TypeError):
        band_power(sinusoid(10.0), sampling_rate)


@pytest.mark.parametrize(
    "data",
    [
        np.array(5.0),
        np.array([]),
        np.empty((2, 0)),
        np.array([1.0]),
        np.array([1.0, np.nan] + [0.0] * 998),
        np.array([1.0, np.inf] + [0.0] * 998),
    ],
)
def test_invalid_data_shape_or_values_rejected(data):
    with pytest.raises(ValueError):
        band_power(data, FS)


@pytest.mark.parametrize(
    "data",
    [
        np.array([1.0 + 1.0j] * 1000),
        np.array(["1"] * 1000),
    ],
)
def test_non_real_numeric_data_rejected(data):
    with pytest.raises(TypeError):
        band_power(data, FS)


@pytest.mark.parametrize(
    "bands",
    [
        {},
        {"bad": (10.0, 5.0)},
        {"bad": (5.0, 5.0)},
        {"bad": (-1.0, 5.0)},
        {"bad": (1.0, float("nan"))},
        {"bad": (1.0,)},
        {"bad": (1.0, 2.0, 3.0)},
        {"a": (1.0, 10.0), "b": (5.0, 15.0)},
    ],
)
def test_malformed_or_overlapping_bands_rejected(bands):
    with pytest.raises(ValueError):
        band_power(sinusoid(10.0), FS, bands=bands)


def test_band_above_nyquist_rejected():
    with pytest.raises(ValueError, match="Nyquist"):
        band_power(sinusoid(10.0), 100, bands={"too_high": (60.0, 70.0)})


@pytest.mark.parametrize("nperseg", [0, 1, -5, 1001])
def test_out_of_range_nperseg_rejected(nperseg):
    with pytest.raises(ValueError):
        band_power(sinusoid(10.0), FS, nperseg=nperseg)


@pytest.mark.parametrize("nperseg", [250.0, "250", True])
def test_non_integer_nperseg_rejected(nperseg):
    with pytest.raises(TypeError):
        band_power(sinusoid(10.0), FS, nperseg=nperseg)


def test_too_coarse_frequency_resolution_rejected():
    # 16 samples at 250 Hz give 15.625 Hz bins, so delta has fewer than 2 bins.
    with pytest.raises(ValueError, match="frequency bins"):
        band_power(sinusoid(10.0, duration=16 / FS), FS)


def test_simulator_signal_has_dominant_alpha_band():
    # The synthetic generator is dominated by a ~10 Hz component (plus a
    # smaller 20 Hz component), so alpha power should exceed beta and theta
    # power on every channel. This checks band_power on multichannel data
    # shaped like the simulator output; it says nothing about human EEG.
    recording = generate_synthetic_eeg(duration_seconds=8, sampling_rate=250, seed=7)
    powers = band_power(recording.data, recording.sampling_rate)

    assert powers["alpha"].shape == recording.data.shape[:-1]
    np.testing.assert_array_less(powers["beta"], powers["alpha"])
    np.testing.assert_array_less(powers["theta"], powers["alpha"])
