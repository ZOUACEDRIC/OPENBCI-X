# Public EEG Dataset Provenance

This guide describes what contributors should document before proposing a public EEG dataset. OPENBCI-X does not require anyone to download or add a dataset to this repository.

## Required record

Every proposed dataset should include:

- **Source:** the organization or publication that distributes the dataset.
- **Citation:** the official article, DOI, or persistent project citation.
- **Version:** the release name or date, plus the source URL and access date.
- **License:** the exact license or terms of use, including whether redistribution is allowed.
- **Access and redistribution:** whether the data is public, requires registration, or has redistribution restrictions.
- **Privacy:** how participant consent and de-identification are documented, and whether the data may contain potentially identifying information.

Do not upload identifiable human EEG recordings, credentials, private links, or data that lacks documented permission.

## Data description

Document the recording characteristics needed to reproduce an analysis:

- Channel names and layout or montage, including reference and ground conventions.
- Sampling rate and signal units.
- Session, subject, task, and trial structure.
- Annotation or event format.
- Any filters already applied, and which filters and preprocessing remain for the proposed experiment.
- Missing-data, dropped-channel, and quality-control procedures.
- Data format and file organization.

State when a value is not documented rather than guessing. Links to manufacturer, repository, or journal documentation are preferable to copied tables.

## Responsible use

Confirm that the proposed license permits the intended research and redistribution. Check whether the dataset owner requires attribution, a registration agreement, or a separate data-use agreement.

Keep participant/session-aware splits and report provenance for derived subsets. Do not include raw participant identifiers in examples or commits.
