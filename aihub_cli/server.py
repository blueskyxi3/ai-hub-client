import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from .ark_proxy import ArkProxy, serialize_sdk_object


SUPPORTED_PATHS = {
    "/v1/chat/completions",
    "/v1/completions",
    "/v1/responses",
}


def run_server(config):
    proxy = ArkProxy(
        base_url=config.ark_base_url,
        api_key=config.ark_api_key,
        encrypted=config.encrypted,
    )
    server = create_server(config.host, config.port, config.api_key, proxy)
    print(f"aihub-cli listening on http://{config.host}:{config.port}", flush=True)
    print(f"using Ark SDK base_url {config.ark_base_url}", flush=True)
    server.serve_forever()


def create_server(host, port, api_key, proxy):
    class Handler(AIHubHandler):
        local_api_key = api_key
        ark_proxy = proxy

    return ThreadingHTTPServer((host, port), Handler)


class AIHubHandler(BaseHTTPRequestHandler):
    local_api_key = None
    ark_proxy = None

    def do_POST(self):
        parsed = urlparse(self.path)

        if not self._authorized():
            self._log_request(HTTPStatus.UNAUTHORIZED, parsed.path)
            self._write_json(HTTPStatus.UNAUTHORIZED, {
                "error": {
                    "message": "Unauthorized",
                    "type": "authentication_error",
                }
            })
            return

        if parsed.path not in SUPPORTED_PATHS:
            self._log_request(HTTPStatus.NOT_FOUND, parsed.path)
            self._write_json(HTTPStatus.NOT_FOUND, {
                "error": {
                    "message": "Only /v1/chat/completions, /v1/completions, and /v1/responses are supported in Ark SDK mode.",
                    "type": "not_found_error",
                }
            })
            return

        try:
            payload = self._read_json_body()
            result = self.ark_proxy.invoke(parsed.path, payload)
            if payload.get("stream") is True:
                self._log_request(HTTPStatus.OK, parsed.path)
                self._write_stream(result, parsed.path)
            else:
                self._log_request(HTTPStatus.OK, parsed.path)
                self._write_json(HTTPStatus.OK, serialize_sdk_object(result))
        except json.JSONDecodeError:
            self._log_request(HTTPStatus.BAD_REQUEST, parsed.path)
            self._write_json(HTTPStatus.BAD_REQUEST, {
                "error": {
                    "message": "Request body must be valid JSON.",
                    "type": "invalid_request_error",
                }
            })
        except Exception as error:
            self._log_request(HTTPStatus.BAD_GATEWAY, parsed.path)
            self._write_json(HTTPStatus.BAD_GATEWAY, {
                "error": {
                    "message": str(error),
                    "type": "upstream_error",
                }
            })

    def log_message(self, format, *args):
        return

    def _log_request(self, status, path):
        print(f"{self.command} {path} -> {int(status)}", flush=True)

    def _authorized(self):
        return self.headers.get("Authorization") == f"Bearer {self.local_api_key}"

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length") or "0")
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def _write_json(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _write_stream(self, result, path):
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()

        for item in result:
            data = serialize_sdk_object(item)
            event_type = data.get("type") if isinstance(data, dict) else None
            if path == "/v1/responses" and event_type:
                self.wfile.write(f"event: {event_type}\n".encode("utf-8"))
            self.wfile.write(f"data: {json.dumps(data, ensure_ascii=False)}\n\n".encode("utf-8"))
            self.wfile.flush()

        if path != "/v1/responses":
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()

        self.close_connection = True
