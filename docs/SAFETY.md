# Safety, Ethics and Data Protection

OPENBCI-X is an educational software and research project. It is not a medical device and must not be used for diagnosis, treatment, clinical monitoring or consequential decisions about people.

## Scope

The project begins with synthetic signals, then may analyze appropriately licensed public datasets and non-invasive scalp EEG collected using supported equipment. It does not design or test implants, invasive electrodes or brain stimulation systems.

## Human recordings

Any research involving other people requires appropriate institutional ethics review where applicable, informed and voluntary consent, clear withdrawal procedures, qualified supervision and compliance with applicable laws. Do not collect more data than necessary. Do not upload identifiable or sensitive recordings to public repositories.

EEG can be sensitive even when names are removed. Review metadata, timestamps, annotations and file headers before sharing.

## Electrical and physical safety

Use commercially supported, battery-powered EEG acquisition equipment according to its manufacturer's instructions. Do not connect homemade electrode circuits to a person. Do not connect a person to mains-powered equipment. Do not build or use DIY neural stimulation circuits.

For device demonstrations:
- Start in simulation.
- Use isolated, low-voltage loads.
- Provide a physical emergency stop for moving actuators.
- Default to a neutral/off state when data quality or confidence is inadequate.
- Require explicit authorization before consequential actions.
- Never connect BCI commands directly to locks, vehicles, medical devices, mains appliances or hazardous machinery.

## Scientific integrity

Document preprocessing and data provenance. Split data by participant or session when appropriate; do not allow overlapping windows from the same recording to leak across train and test sets. Report uncertainty, class imbalance and negative results. Do not equate model labels with a person's thoughts, intentions or mental state.

## Privacy

Store data locally by default, restrict access, encrypt sensitive records and define retention/deletion practices. Obtain permission before sharing data. Never commit secrets, identifiers or private recordings.
