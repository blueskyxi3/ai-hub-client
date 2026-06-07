import tempfile
import unittest
from pathlib import Path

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

    def test_bool_value_accepts_common_strings(self):
        self.assertTrue(bool_value("true"))
        self.assertFalse(bool_value("false"))


if __name__ == "__main__":
    unittest.main()
