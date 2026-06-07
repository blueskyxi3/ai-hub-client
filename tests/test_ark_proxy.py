import unittest

from aihub_cli.ark_proxy import ArkProxy, serialize_sdk_object


class FakeEndpoint:
    def __init__(self):
        self.payload = None

    def create(self, **payload):
        self.payload = payload
        return {"ok": True}


class FakeClient:
    def __init__(self):
        self.chat_endpoint = FakeEndpoint()
        self.completions_endpoint = FakeEndpoint()
        self.responses_endpoint = FakeEndpoint()
        self.chat = type("Chat", (), {
            "completions": self.chat_endpoint,
        })()
        self.completions = self.completions_endpoint
        self.responses = self.responses_endpoint


class ArkProxyTest(unittest.TestCase):
    def test_chat_completion_uses_sdk_and_adds_encryption_header(self):
        client = FakeClient()
        proxy = ArkProxy("http://example.test/v1", "sk-test", client=client)

        result = proxy.invoke("/v1/chat/completions", {"model": "demo", "messages": []})

        self.assertEqual(result, {"ok": True})
        self.assertEqual(client.chat_endpoint.payload["extra_headers"]["x-is-encrypted"], "true")

    def test_responses_uses_sdk_without_transforming_payload(self):
        client = FakeClient()
        proxy = ArkProxy("http://example.test/v1", "sk-test", client=client)
        payload = {"model": "demo", "input": "hello", "stream": False}

        proxy.invoke("/v1/responses", payload)

        self.assertEqual(client.responses_endpoint.payload["input"], "hello")

    def test_existing_extra_headers_are_preserved(self):
        client = FakeClient()
        proxy = ArkProxy("http://example.test/v1", "sk-test", client=client)

        proxy.invoke("/v1/responses", {
            "model": "demo",
            "input": "hello",
            "extra_headers": {"x-custom": "1"},
        })

        self.assertEqual(client.responses_endpoint.payload["extra_headers"]["x-custom"], "1")
        self.assertEqual(client.responses_endpoint.payload["extra_headers"]["x-is-encrypted"], "true")

    def test_serialize_sdk_object_supports_model_dump(self):
        class Object:
            def model_dump(self):
                return {"message": "ok"}

        self.assertEqual(serialize_sdk_object(Object()), {"message": "ok"})


if __name__ == "__main__":
    unittest.main()
