import argparse
import os

from .config import Config, bool_value, first_present, load_yaml_config
from .server import run_server


def main():
    parser = argparse.ArgumentParser(prog="aihub-cli")
    subparsers = parser.add_subparsers(dest="command")

    start = subparsers.add_parser("start")
    start.add_argument("--config", default=os.getenv("AIHUB_CONFIG"))
    start.add_argument("--api-key")
    start.add_argument("--ark-base-url")
    start.add_argument("--ark-api-key")
    start.add_argument("--host")
    start.add_argument("--port", type=int)
    start.add_argument(
        "--encrypted",
        choices=["true", "false"],
        help="Set x-is-encrypted=true on Ark SDK requests. Defaults to true.",
    )

    args = parser.parse_args()

    if args.command != "start":
        parser.print_help()
        raise SystemExit(1)

    file_config = load_yaml_config(args.config)
    config = Config(
        api_key=first_present(args.api_key, file_config.get("api_key"), os.getenv("AIHUB_API_KEY")),
        ark_base_url=first_present(
            args.ark_base_url,
            file_config.get("ark_base_url"),
            os.getenv("ARK_BASE_URL"),
            os.getenv("CHANNEL_BASE_URL"),
        ),
        ark_api_key=first_present(
            args.ark_api_key,
            file_config.get("ark_api_key"),
            os.getenv("ARK_API_KEY"),
            os.getenv("CHANNEL_API_KEY"),
        ),
        host=first_present(args.host, file_config.get("host"), os.getenv("HOST"), "127.0.0.1"),
        port=int(first_present(args.port, file_config.get("port"), os.getenv("PORT"), 8080)),
        encrypted=bool_value(first_present(args.encrypted, file_config.get("encrypted"), os.getenv("ARK_ENCRYPTED")), True),
    )
    config.validate()
    run_server(config)
