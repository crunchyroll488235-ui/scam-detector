"""Settings shared by every pipeline stage: folder paths and the random seed."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT / "data" / "raw"            # git-ignored, may hold personal details
INTERIM_DIR = ROOT / "data" / "interim"    # git-ignored, partly processed
PROCESSED_DIR = ROOT / "data" / "processed"
SOURCES_CSV = ROOT / "data" / "sources.csv"
MODELS_DIR = ROOT / "models"
FIGURES_DIR = ROOT / "reports" / "figures"
TABLES_DIR = ROOT / "reports" / "tables"

# One seed for everything random, so each run gives the same result.
SEED = 42
