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

    def test_start_explains_how_to_fix_blank_yaml_fields(self):
        cases = (
            ("local API key", "api_key", "AIHUB_API_KEY", "--api-key"),
            ("Ark base URL", "ark_base_url", "ARK_BASE_URL", "--ark-base-url"),
            ("Ark API key", "ark_api_key", "ARK_API_KEY", "--ark-api-key"),
        )
        environment = {
            "AIHUB_API_KEY": "test-local",
            "ARK_BASE_URL": "https://example.invalid/v1",
            "ARK_API_KEY": "test-ark",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.yaml"
            with (
                patch.dict("os.environ", environment, clear=True),
                patch("sys.argv", ["aihub-cli", "start", "--config", str(path)]),
                patch("aihub_cli.cli.run_server") as run_server,
            ):
                for label, field, env_var, flag in cases:
                    with self.subTest(field=field):
                        run_server.reset_mock()
                        path.write_text(f'{field}: ""\n', encoding="utf-8")
                        with self.assertRaises(SystemExit) as error:
                            main()
                        run_server.assert_not_called()
                        self.assertEqual(
                            str(error.exception),
                            f"Missing {label}. Fill in {field} in the YAML config, "
                            f"remove the blank YAML field and set {env_var}, or pass {flag}.",
                        )

                        path.write_text("", encoding="utf-8")
                        main()
                        run_server.assert_called_once()
                        config = run_server.call_args.args[0]
                        self.assertEqual(getattr(config, field), environment[env_var])

    def test_bool_value_accepts_common_strings(self):
        self.assertTrue(bool_value("true"))
        self.assertFalse(bool_value("false"))


if __name__ == "__main__":
    unittest.main()
