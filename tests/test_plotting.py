"""Tests for the synthetic EEG visualization example (issue #1).

Matplotlib is optional, so these tests are skipped where it is not
installed (e.g. a plain ``pip install -e ".[dev]"`` environment).
"""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("matplotlib")

from openbcix.plotting import SYNTHETIC_NOTICE, plot_recording
from openbcix.simulator import DEFAULT_CHANNELS, generate_synthetic_eeg

EXAMPLE_PATH = Path(__file__).resolve().parents[1] / "examples" / "plot_synthetic_eeg.py"


def _load_example_module():
    spec = importlib.util.spec_from_file_location("plot_synthetic_eeg", EXAMPLE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_plot_has_one_labelled_axis_per_channel():
    recording = generate_synthetic_eeg(duration_seconds=2, sampling_rate=250, seed=1)
    fig = plot_recording(recording)
    try:
        assert len(fig.axes) == recording.data.shape[0] == 8
        for ax, channel in zip(fig.axes, DEFAULT_CHANNELS, strict=True):
            assert ax.get_ylabel() == f"{channel} (uV)"
            assert len(ax.lines) == 1
            np.testing.assert_allclose(ax.lines[0].get_xdata(), recording.times)
        assert fig.axes[-1].get_xlabel() == "Time (s)"
        assert "synthetic" in fig._suptitle.get_text().lower()
        assert SYNTHETIC_NOTICE in fig._suptitle.get_text()
        texts = " ".join(text.get_text() for text in fig.texts).lower()
        assert "synthetic" in texts
        assert "not human" in texts
    finally:
        import matplotlib.pyplot as plt

        plt.close(fig)


def test_plot_saves_png_to_given_path(tmp_path):
    recording = generate_synthetic_eeg(duration_seconds=2, sampling_rate=250, seed=1)
    output_path = tmp_path / "nested" / "synthetic_eeg.png"
    fig = plot_recording(recording, output_path=output_path)
    import matplotlib.pyplot as plt

    plt.close(fig)
    assert output_path.is_file()
    assert output_path.stat().st_size > 0
    # PNG magic bytes.
    assert output_path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_load_synthetic_csv_round_trip(tmp_path):
    example = _load_example_module()
    recording = generate_synthetic_eeg(duration_seconds=2, sampling_rate=250, seed=3)
    csv_path = tmp_path / "synthetic_eeg.csv"
    # Same layout as examples/generate_synthetic_eeg.py writes.
    np.savetxt(
        csv_path,
        np.column_stack([recording.times, *recording.data, recording.labels]),
        delimiter=",",
        header=",".join(["time_s", *recording.channel_names, "label"]),
        comments="",
    )

    loaded = example.load_synthetic_csv(csv_path)

    assert loaded.channel_names == recording.channel_names
    assert loaded.data.shape == recording.data.shape
    assert loaded.sampling_rate == recording.sampling_rate
    np.testing.assert_allclose(loaded.data, recording.data)
    np.testing.assert_array_equal(loaded.labels, recording.labels)


def test_load_synthetic_csv_rejects_bad_header(tmp_path):
    example = _load_example_module()
    bad_path = tmp_path / "bad.csv"
    bad_path.write_text("foo,bar\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="expected header"):
        example.load_synthetic_csv(bad_path)


def test_example_main_writes_png(tmp_path):
    example = _load_example_module()
    output_path = tmp_path / "plot.png"
    assert example.main(["--output", str(output_path), "--duration-seconds", "2"]) == 0
    assert output_path.is_file()
    assert output_path.stat().st_size > 0
