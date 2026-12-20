import numpy as np
import pytest

from openbcix.signal_quality import (
    add_clipping,
    add_line_noise,
    add_transient,
    clipping_fraction,
    count_transients,
    line_noise_ratio,
    make_artifact_demo,
    rms,
    signal_quality_report,
    transient_fraction,
)


def _sine(frequency: float, sampling_rate: int = 250, seconds: float = 4.0):
    times = np.arange(int(sampling_rate * seconds)) / sampling_rate
    return np.sin(2 * np.pi * frequency * times)


# --- artefact injection ---------------------------------------------------


def test_add_clipping_caps_both_polarities_without_mutating_input():
    signal = np.array([-20.0, -5.0, 0.0, 5.0, 20.0])
    clipped = add_clipping(signal, clip_level=10.0)
    np.testing.assert_array_equal(clipped, [-10.0, -5.0, 0.0, 5.0, 10.0])
    np.testing.assert_array_equal(signal, [-20.0, -5.0, 0.0, 5.0, 20.0])


def test_add_clipping_rejects_non_positive_level():
    with pytest.raises(ValueError):
        add_clipping(np.zeros(4), clip_level=0.0)
    with pytest.raises(ValueError):
        add_clipping(np.zeros(4), clip_level=-1.0)


def test_add_line_noise_adds_expected_sinusoid():
    signal = np.zeros(250)
    noisy = add_line_noise(signal, sampling_rate=250, frequency=50.0, amplitude=3.0)
    np.testing.assert_allclose(noisy, 3.0 * _sine(50.0, seconds=1.0))
    np.testing.assert_array_equal(signal, np.zeros(250))


def test_add_line_noise_rejects_frequency_at_or_above_nyquist():
    with pytest.raises(ValueError):
        add_line_noise(np.zeros(10), sampling_rate=100, frequency=50.0)
    with pytest.raises(ValueError):
        add_line_noise(np.zeros(10), sampling_rate=100, frequency=0.0)
    with pytest.raises(ValueError):
        add_line_noise(np.zeros(10), sampling_rate=100, amplitude=-1.0)


def test_add_transient_peaks_in_middle_and_leaves_outside_unchanged():
    signal = np.zeros(250)
    bumped = add_transient(
        signal, sampling_rate=250, start_seconds=0.4, duration_seconds=0.2, amplitude=30.0
    )
    assert bumped.max() == pytest.approx(30.0)
    assert np.argmax(bumped) == pytest.approx(125, abs=2)
    np.testing.assert_array_equal(bumped[:100], np.zeros(100))
    np.testing.assert_array_equal(bumped[150:], np.zeros(100))
    np.testing.assert_array_equal(signal, np.zeros(250))


def test_add_transient_rejects_windows_outside_signal():
    with pytest.raises(ValueError):
        add_transient(np.zeros(250), 250, start_seconds=0.9, duration_seconds=0.2, amplitude=1.0)
    with pytest.raises(ValueError):
        add_transient(np.zeros(250), 250, start_seconds=-0.1, duration_seconds=0.2, amplitude=1.0)
    with pytest.raises(ValueError):
        add_transient(np.zeros(250), 250, start_seconds=0.0, duration_seconds=0.0, amplitude=1.0)


# --- quality metrics -------------------------------------------------------


def test_rms_known_value():
    assert rms(np.array([3.0, 4.0])) == pytest.approx(np.sqrt(12.5))


def test_clipping_fraction_known_values():
    clipped = np.array([0.0, 10.0, 10.0, 0.0, -10.0])
    assert clipping_fraction(clipped, clip_level=10.0) == pytest.approx(0.6)
    assert clipping_fraction(clipped, clip_level=20.0) == 0.0
    assert clipping_fraction(np.zeros(5)) == 0.0


def test_clipping_fraction_inferred_level_separates_flat_tops_from_peak():
    # 10.3 Hz does not align with the sampling grid, so only a few samples
    # reach the clean peak, unlike the many samples pinned at the clip level.
    clean = _sine(10.3)
    hard_clipped = add_clipping(clean, clip_level=0.3)
    assert clipping_fraction(hard_clipped) > 0.2
    assert clipping_fraction(clean) < 0.01


def test_line_noise_ratio_high_for_line_sine_and_low_otherwise():
    assert line_noise_ratio(_sine(50.0), sampling_rate=250) > 0.8
    assert line_noise_ratio(_sine(10.0), sampling_rate=250) < 0.05
    assert line_noise_ratio(np.zeros(1000), sampling_rate=250) == 0.0


def test_line_noise_ratio_rejects_band_outside_nyquist():
    with pytest.raises(ValueError):
        line_noise_ratio(np.zeros(100), sampling_rate=100, line_frequency=49.0, bandwidth=4.0)
    with pytest.raises(ValueError):
        line_noise_ratio(np.zeros(100), sampling_rate=0)


def test_transient_metrics_count_contiguous_runs():
    signal = np.array([0.0, 30.0, 30.0, 0.0, -40.0, 0.0, 30.0])
    assert count_transients(signal, threshold=25.0) == 3
    assert transient_fraction(signal, threshold=25.0) == pytest.approx(4 / 7)
    assert count_transients(signal, threshold=100.0) == 0
    with pytest.raises(ValueError):
        count_transients(signal, threshold=0.0)


def test_metrics_reject_empty_multichannel_and_nonfinite_signals():
    with pytest.raises(ValueError):
        rms(np.array([]))
    with pytest.raises(ValueError):
        rms(np.zeros((2, 10)))
    with pytest.raises(ValueError):
        rms(np.array([1.0, np.nan]))


def test_report_without_transient_threshold_leaves_transient_fields_unset():
    report = signal_quality_report(_sine(50.0), sampling_rate=250)
    assert report.transient_count is None
    assert report.transient_fraction is None
    assert report.line_noise_ratio > 0.8
    # At 10 Hz the sampled peak is close to the true sine peak.
    assert signal_quality_report(_sine(10.0), 250).crest_factor == pytest.approx(
        np.sqrt(2), abs=0.05
    )


def test_report_on_zero_signal_has_zero_crest_factor():
    report = signal_quality_report(np.zeros(100), sampling_rate=250, transient_threshold=1.0)
    assert report.rms == 0.0
    assert report.crest_factor == 0.0
    assert report.transient_count == 0


# --- labelled synthetic demonstration --------------------------------------


def test_demo_variants_have_expected_shapes_and_differ_from_clean():
    demo = make_artifact_demo()
    for variant in (demo.clean, demo.clipped, demo.line_noise, demo.transient):
        assert variant.shape == demo.clean.shape == (2000,)
    assert not np.array_equal(demo.clipped, demo.clean)
    assert not np.array_equal(demo.line_noise, demo.clean)
    assert not np.array_equal(demo.transient, demo.clean)
    assert demo.clean.copy().max() > demo.clip_level  # clean reaches beyond clip level
    assert np.max(np.abs(demo.clipped)) == pytest.approx(demo.clip_level)


def test_demo_metrics_flag_each_injected_artefact():
    demo = make_artifact_demo()
    kwargs = {
        "sampling_rate": demo.sampling_rate,
        "line_frequency": demo.line_frequency,
        "transient_threshold": demo.transient_threshold,
    }
    clean = signal_quality_report(demo.clean, **kwargs)
    clipped = signal_quality_report(demo.clipped, **kwargs)
    line_noisy = signal_quality_report(demo.line_noise, **kwargs)
    transient = signal_quality_report(demo.transient, **kwargs)

    assert clipped.clipping_fraction > clean.clipping_fraction
    assert line_noisy.line_noise_ratio > 0.3 > clean.line_noise_ratio
    assert transient.transient_count == 2
    assert transient.transient_fraction > clean.transient_fraction
    assert transient.crest_factor > clean.crest_factor


def test_demo_is_reproducible_and_seed_sensitive():
    first = make_artifact_demo(seed=7)
    second = make_artifact_demo(seed=7)
    np.testing.assert_array_equal(first.clean, second.clean)
    assert not np.array_equal(first.clean, make_artifact_demo(seed=8).clean)


def test_demo_rejects_unknown_channel_and_overflowing_transient():
    with pytest.raises(ValueError):
        make_artifact_demo(channel="Nope")
    with pytest.raises(ValueError):
        make_artifact_demo(transient_starts_seconds=(7.9,))
