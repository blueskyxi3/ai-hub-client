from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Config:
    api_key: str | None
    ark_base_url: str | None
    ark_api_key: str | None
    host: str
    port: int
    encrypted: bool

    def validate(self):
        if not self.api_key:
            raise SystemExit(
                "Missing local API key. Fill in api_key in the YAML config, "
                "remove the blank YAML field and set AIHUB_API_KEY, or pass --api-key."
            )

        if not self.ark_base_url:
            raise SystemExit(
                "Missing Ark base URL. Fill in ark_base_url in the YAML config, "
                "remove the blank YAML field and set ARK_BASE_URL, or pass --ark-base-url."
            )

        if not self.ark_api_key:
            raise SystemExit(
                "Missing Ark API key. Fill in ark_api_key in the YAML config, "
                "remove the blank YAML field and set ARK_API_KEY, or pass --ark-api-key."
            )

        if self.port <= 0 or self.port > 65535:
            raise SystemExit("Invalid port. Use a number between 1 and 65535.")


def load_yaml_config(path):
    if not path:
        return {}

    config_path = Path(path).expanduser()
    if not config_path.exists():
        raise SystemExit(f"Config file not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}

    if not isinstance(data, dict):
        raise SystemExit("Config file must contain a YAML object.")

    return data


def first_present(*values):
    for value in values:
        if value is not None:
            return value
    return None


def bool_value(value, default=True):
    if value is None:
        return default

    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1", "yes", "on"}:
            return True
        if normalized in {"false", "0", "no", "off"}:
            return False

    raise SystemExit("encrypted must be true or false.")
