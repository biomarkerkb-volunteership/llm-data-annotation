import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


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