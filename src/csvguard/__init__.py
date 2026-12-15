"""Zero-dependency CSV/TSV schema, header, and ragged-row validator."""

from .validator import Finding, Report, validate_csv

__all__ = ["Finding", "Report", "validate_csv"]
__version__ = "0.1.0"
