import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aihub_cli.cli import main
from aihub_cli.config import bool_value, load_yaml_config


class ConfigTest(unittest.TestCase):
    def test_load_yaml_config(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.yaml"
            path.write_text(
                "api_key: sk-local\nport: 8080\nencrypted: true\n",
                encoding="utf-8",
            )

            config = load_yaml_config(path)

            self.assertEqual(config["api_key"], "sk-local")
            self.assertEqual(config["port"], 8080)
            self.assertTrue(config["encrypted"])

    def test_start_reports_yaml_field_for_missing_required_value(self):
        cases = (
            ("", "api_key", "AIHUB_API_KEY", "--api-key"),
            ("api_key: test-local\n", "ark_base_url", "ARK_BASE_URL", "--ark-base-url"),
            (
                "api_key: test-local\nark_base_url: https://example.invalid/v1\n",
                "ark_api_key",
                "ARK_API_KEY",
                "--ark-api-key",
            ),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.yaml"
            with (
                patch.dict("os.environ", clear=True),
                patch("sys.argv", ["aihub-cli", "start", "--config", str(path)]),
                patch("aihub_cli.cli.run_server") as run_server,
            ):
                for yaml_text, field, env_var, flag in cases:
                    with self.subTest(field=field):
                        path.write_text(yaml_text, encoding="utf-8")
                        with self.assertRaises(SystemExit) as error:
                            main()
                        self.assertIn(f"{field} in the YAML config", str(error.exception))
                        self.assertIn(env_var, str(error.exception))
                        self.assertIn(flag, str(error.exception))

        run_server.assert_not_called()

    def test_start_accepts_empty_yaml_with_environment_config(self):
        environment = {
            "AIHUB_API_KEY": "test-local",
            "ARK_BASE_URL": "https://example.invalid/v1",
            "ARK_API_KEY": "test-ark",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.yaml"
            path.touch()
            with (
                patch.dict("os.environ", environment, clear=True),
                patch("sys.argv", ["aihub-cli", "start", "--config", str(path)]),
                patch("aihub_cli.cli.run_server") as run_server,
            ):
                main()

        run_server.assert_called_once()

    def test_bool_value_accepts_common_strings(self):
        self.assertTrue(bool_value("true"))
        self.assertFalse(bool_value("false"))


if __name__ == "__main__":
    unittest.main()
