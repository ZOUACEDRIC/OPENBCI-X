import numpy as np
import pytest

from openbcix.simulator import DEFAULT_CHANNELS, generate_synthetic_eeg


def test_generator_shape_and_metadata():
    eeg = generate_synthetic_eeg(duration_seconds=8, sampling_rate=250, seed=7)
    assert eeg.data.shape == (8, 2000)
    assert eeg.channel_names == DEFAULT_CHANNELS
    assert eeg.labels.shape == (2000,)
    assert set(np.unique(eeg.labels)).issubset({0, 1, 2})
    assert eeg.times[-1] < 8


def test_generator_is_reproducible():
    first = generate_synthetic_eeg(seed=123)
    second = generate_synthetic_eeg(seed=123)
    np.testing.assert_array_equal(first.data, second.data)
    np.testing.assert_array_equal(first.labels, second.labels)


def test_invalid_parameters():
    with pytest.raises(ValueError):
        generate_synthetic_eeg(duration_seconds=0)
    with pytest.raises(ValueError):
        generate_synthetic_eeg(sampling_rate=50)
    with pytest.raises(ValueError):
        generate_synthetic_eeg(channel_names=())
