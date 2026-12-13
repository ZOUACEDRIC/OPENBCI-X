"""Generate a small synthetic EEG CSV for the first software milestone."""

from pathlib import Path

import numpy as np

from openbcix.simulator import generate_synthetic_eeg


def main() -> None:
    recording = generate_synthetic_eeg()
    output_dir = Path("data/generated")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "synthetic_eeg.csv"

    columns = [recording.times, *recording.data, recording.labels]
    header = ",".join(["time_s", *recording.channel_names, "label"])
    np.savetxt(
        output_path,
        np.column_stack(columns),
        delimiter=",",
        header=header,
        comments="",
    )
    print(f"Wrote {recording.data.shape[0]} channels to {output_path}")
    print("Labels: 0=rest, 1=left-imagery proxy, 2=right-imagery proxy")
    print("NOTICE: these are synthetic signals, not human EEG.")


if __name__ == "__main__":
    main()
