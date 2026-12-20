"""Plot the eight-channel synthetic EEG recording.

Beginner-friendly example: by default it generates a fresh synthetic
recording with :func:`openbcix.simulator.generate_synthetic_eeg` and
saves a PNG with one labelled subplot per channel. Pass ``--input``
to plot a CSV produced by ``examples/generate_synthetic_eeg.py``
instead. No absolute paths are hard-coded; every path is a CLI option
with a relative default.

Examples:
    python examples/plot_synthetic_eeg.py

    python examples/generate_synthetic_eeg.py
    python examples/plot_synthetic_eeg.py \\
        --input data/generated/synthetic_eeg.csv \\
        --output data/generated/synthetic_eeg.png

    python examples/plot_synthetic_eeg.py --show

Matplotlib is optional (see ``pyproject.toml``): install it with
``pip install -e ".[analysis]"`` or ``pip install matplotlib``.
The signals are synthetic/simulated, not human EEG.
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from openbcix.plotting import plot_recording
from openbcix.simulator import SyntheticEEG, generate_synthetic_eeg

DEFAULT_OUTPUT = Path("data/generated") / "synthetic_eeg.png"


def load_synthetic_csv(path: str | Path) -> SyntheticEEG:
    """Load a CSV written by ``examples/generate_synthetic_eeg.py``.

    Expected header: ``time_s,<channel names...>,label`` with data in
    microvolts. The sampling rate is inferred from the time column.
    """
    csv_path = Path(path)
    with csv_path.open(newline="") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise ValueError(f"{csv_path} is empty") from exc
        rows = [[float(value) for value in row] for row in reader if row]

    if len(header) < 3 or header[0] != "time_s" or header[-1] != "label":
        raise ValueError(
            f"{csv_path}: expected header 'time_s,<channels...>,label', "
            f"got {','.join(header)!r}"
        )
    if not rows:
        raise ValueError(f"{csv_path} contains no data rows")

    array = np.asarray(rows, dtype=float)
    times = array[:, 0]
    labels = array[:, -1].astype(np.int64)
    data = array[:, 1:-1].T  # (channels, samples)
    if len(times) > 1:
        sampling_rate = round(1.0 / float(np.median(np.diff(times))))
    else:
        sampling_rate = 250
    return SyntheticEEG(
        data=data,
        sampling_rate=sampling_rate,
        channel_names=tuple(header[1:-1]),
        labels=labels,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Plot the eight-channel synthetic EEG recording "
            "(simulated signals, not human recordings)."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help=(
            "Optional CSV from examples/generate_synthetic_eeg.py to plot "
            "instead of generating a fresh synthetic recording."
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Where to save the PNG plot (default: {DEFAULT_OUTPUT}).",
    )
    parser.add_argument(
        "--duration-seconds",
        type=float,
        default=12.0,
        help="Duration to generate when --input is not given (default: 12).",
    )
    parser.add_argument(
        "--sampling-rate",
        type=int,
        default=250,
        help="Sampling rate in Hz when generating (default: 250).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed when generating (default: 42).",
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Also open the plot in a window (requires a display).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    try:
        if args.input is not None:
            recording = load_synthetic_csv(args.input)
        else:
            recording = generate_synthetic_eeg(
                duration_seconds=args.duration_seconds,
                sampling_rate=args.sampling_rate,
                seed=args.seed,
            )
        fig = plot_recording(recording, output_path=args.output, show=args.show)
    except (ImportError, OSError, ValueError) as exc:
        raise SystemExit(f"Error: {exc}") from exc

    import matplotlib.pyplot as plt

    plt.close(fig)
    print(f"Wrote plot of {recording.data.shape[0]} channels to {args.output}")
    print("NOTICE: synthetic recording, not human EEG.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
