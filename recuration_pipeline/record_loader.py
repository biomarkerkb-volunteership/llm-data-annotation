import json
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


# Configuration loading

def load_config(config_path):
    config_path = Path(config_path)

    with config_path.open(encoding="utf-8") as file:
        config = json.load(file)

    path_fields = [
        "input_file",
        "output_dir",
        "qc_file",
        "checkpoint_file"
    ]

    for field in path_fields:
        config[field] = BASE_DIR / config[field]

    config["vocabulary_files"] = {
        field: BASE_DIR / path
        for field, path in config["vocabulary_files"].items()
    }

    if not config["input_file"].is_file():
        raise FileNotFoundError(config["input_file"])

    return config


# Dataset loading

def load_records(file_path, delimiter="\t"):
    """Load records from a delimited dataset."""
    return pd.read_csv(file_path, sep=delimiter)


def load_configured_records(config):
    """Load and normalize records using dataset configuration."""

    records = pd.read_csv(
        config["input_file"],
        sep=config["delimiter"],
        dtype=str,
        keep_default_na=False
    )

    column_mapping = config["column_mapping"]

    missing_columns = [
        source
        for source in column_mapping.values()
        if source not in records.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing dataset columns: {missing_columns}"
        )

    rename_mapping = {
        source: standard
        for standard, source in column_mapping.items()
    }

    records = records.rename(columns=rename_mapping)

    if records.columns.duplicated().any():
        raise ValueError("Duplicate columns after normalization.")

    return records


def get_record(df, biomarker_id):
    """Retrieve one record by biomarker ID."""

    record = df[df["biomarker_id"] == biomarker_id]

    if record.empty:
        print(f"Record {biomarker_id} not found.")
        return None

    return record.iloc[0]


# Controlled vocabulary loading

def load_vocabulary(file_path):
    """Load allowed terms from a controlled vocabulary file."""

    with open(file_path, "r", encoding="utf-8") as file:
        terms = {
            line.strip()
            for line in file
            if line.strip()
        }

    return terms