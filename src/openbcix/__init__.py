"""OPENBCI-X: open-source EEG and BCI research tools."""

from .features import DEFAULT_BANDS, band_power

__all__ = ["DEFAULT_BANDS", "__version__", "band_power"]
__version__ = "0.1.0"
