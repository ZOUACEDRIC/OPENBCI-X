"""Plot synthetic EEG recordings with Matplotlib.

Matplotlib is an optional dependency. Install it with::

    pip install -e ".[analysis]"

or on its own with ``pip install matplotlib``. It is not required to
import :mod:`openbcix.simulator` or to run the core tests.
"""

from pathlib import Path

from openbcix.simulator import SyntheticEEG

SYNTHETIC_NOTICE = "Synthetic EEG (simulated signals, not human recordings)"


def _import_pyplot(show: bool):
    """Import Matplotlib, with an install hint if it is missing."""
    try:
        import matplotlib
    except ImportError as exc:  # pragma: no cover - exercised only without extra
        raise ImportError(
            "matplotlib is required for plotting. Install the optional "
            'analysis extra with: pip install -e ".[analysis]" '
            "or install matplotlib on its own: pip install matplotlib"
        ) from exc
    if not show:
        # Avoid opening a window / failing on headless machines.
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    return plt


def plot_recording(
    recording: SyntheticEEG,
    output_path: str | Path | None = None,
    *,
    show: bool = False,
):
    """Return a figure with one labelled subplot per channel.

    The title and footer state clearly that the recording is synthetic.
    If ``output_path`` is given, the figure is also saved there (parent
    directories are created). The caller owns the figure and should
    close it with ``matplotlib.pyplot.close(fig)`` when done.
    """
    plt = _import_pyplot(show)
    times = recording.times
    n_channels = len(recording.channel_names)

    fig, axes = plt.subplots(
        n_channels,
        1,
        sharex=True,
        figsize=(12, max(2.0 * n_channels, 3.0)),
        squeeze=False,
    )
    axes = axes[:, 0]

    for ax, channel_name, channel_data in zip(
        axes, recording.channel_names, recording.data, strict=True
    ):
        ax.plot(times, channel_data, linewidth=0.8)
        ax.set_ylabel(f"{channel_name} (uV)")
        ax.grid(True, linewidth=0.4, alpha=0.6)
        ax.set_xlim(times[0], times[-1])

    axes[-1].set_xlabel("Time (s)")
    fig.suptitle(SYNTHETIC_NOTICE, fontsize=14, fontweight="bold")
    fig.text(
        0.5,
        0.01,
        f"{SYNTHETIC_NOTICE}. Sampling rate: {recording.sampling_rate} Hz. "
        "Simulated signals only; not human EEG.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))

    if output_path is not None:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150)
    if show:
        plt.show()
    return fig
