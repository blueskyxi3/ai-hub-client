import json
import threading
import unittest
from http.client import HTTPConnection

from aihub_cli.server import create_server


class FakeProxy:
    def __init__(self):
        self.calls = []

    def invoke(self, path, payload):
        self.calls.append((path, payload))
        if payload.get("stream"):
            return iter([
                {"type": "response.created", "value": 1},
                {"type": "response.done", "value": 2},
            ])
        return {"id": "resp_test", "payload": payload}


class ServerTest(unittest.TestCase):
    def start_server(self):
        proxy = FakeProxy()
        server = create_server("127.0.0.1", 0, "sk-local", proxy)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server, proxy

    def test_rejects_missing_api_key(self):
        server, proxy = self.start_server()
        try:
            response, body = request(server, "/v1/responses", {}, {"model": "demo"})

            self.assertEqual(response.status, 401)
            self.assertEqual(proxy.calls, [])
        finally:
            server.shutdown()
            server.server_close()

    def test_forwards_responses_payload_to_sdk_proxy(self):
        server, proxy = self.start_server()
        try:
            response, body = request(
                server,
                "/v1/responses",
                {"Authorization": "Bearer sk-local"},
                {"model": "demo", "input": "hello"},
            )

            self.assertEqual(response.status, 200)
            self.assertEqual(proxy.calls, [("/v1/responses", {"model": "demo", "input": "hello"})])
            self.assertEqual(json.loads(body)["payload"]["input"], "hello")
        finally:
            server.shutdown()
            server.server_close()

    def test_streams_response_events(self):
        server, proxy = self.start_server()
        try:
            response, body = request(
                server,
                "/v1/responses",
                {"Authorization": "Bearer sk-local"},
                {"model": "demo", "input": "hello", "stream": True},
            )

            self.assertEqual(response.status, 200)
            self.assertIn("event: response.created", body)
            self.assertIn("event: response.done", body)
        finally:
            server.shutdown()
            server.server_close()


def request(server, path, headers, payload):
    host, port = server.server_address
    connection = HTTPConnection(host, port)
    body = json.dumps(payload).encode("utf-8")
    next_headers = {
        "Content-Type": "application/json",
        "Content-Length": str(len(body)),
        **headers,
    }
    connection.request("POST", path, body=body, headers=next_headers)
    response = connection.getresponse()
    response_body = response.read().decode("utf-8")
    connection.close()
    return response, response_body


if __name__ == "__main__":
    unittest.main()
