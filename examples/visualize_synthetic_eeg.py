"""Plot the project's illustrative synthetic EEG recording.

Install the optional analysis dependencies first:
    pip install -e ".[analysis]"
Then run:
    python examples/visualize_synthetic_eeg.py
The plot is synthetic software-test data, not a human EEG recording.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from openbcix.simulator import generate_synthetic_eeg


LABEL_NAMES = {0: "Rest", 1: "Left-proxy", 2: "Right-proxy"}


def main() -> None:
    recording = generate_synthetic_eeg()
    figure, axes = plt.subplots(
        len(recording.channel_names) + 1,
        1,
        figsize=(13, 11),
        sharex=True,
        gridspec_kw={"height_ratios": [1] * len(recording.channel_names) + [0.55]},
    )

    # Offset traces for readability; offsets are visual only.
    for index, (axis, channel) in enumerate(
        zip(axes[:-1], recording.channel_names, strict=True)
    ):
        axis.plot(recording.times, recording.data[index], linewidth=0.65)
        axis.set_ylabel(f"{channel}\nµV")
        axis.grid(True, alpha=0.2)

    label_axis = axes[-1]
    label_axis.step(recording.times, recording.labels, where="post")
    label_axis.set_yticks(list(LABEL_NAMES), list(LABEL_NAMES.values()))
    label_axis.set_ylabel("Epoch")
    label_axis.set_xlabel("Time (seconds)")
    label_axis.grid(True, alpha=0.2)

    figure.suptitle(
        "OPENBCI-X — synthetic EEG demonstration\n"
        "ARTIFICIAL DATA ONLY · NOT A HUMAN EEG RECORDING",
        fontsize=14,
    )
    figure.tight_layout()

    output_dir = Path("data/generated")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "synthetic_eeg_visualization.png"
    figure.savefig(output_path, dpi=160, bbox_inches="tight")
    print(f"Saved visualization to {output_path}")
    print("NOTICE: the signals and epoch labels are artificial demonstration data.")
    plt.show()


if __name__ == "__main__":
    main()
