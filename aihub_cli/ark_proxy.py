import json


class ArkProxy:
    def __init__(self, base_url, api_key, encrypted=True, client=None):
        self.encrypted = encrypted
        self.client = client or self._create_client(base_url, api_key)

    def invoke(self, path, payload):
        payload = self._with_encryption_header(dict(payload))

        if path == "/v1/chat/completions":
            return self.client.chat.completions.create(**payload)

        if path == "/v1/completions":
            return self.client.completions.create(**payload)

        if path == "/v1/responses":
            return self.client.responses.create(**payload)

        raise ValueError(f"Unsupported SDK path: {path}")

    def _with_encryption_header(self, payload):
        if not self.encrypted:
            return payload

        extra_headers = dict(payload.get("extra_headers") or {})
        extra_headers.setdefault("x-is-encrypted", "true")
        payload["extra_headers"] = extra_headers
        return payload

    @staticmethod
    def _create_client(base_url, api_key):
        from volcenginesdkarkruntime import Ark

        return Ark(base_url=base_url, api_key=api_key)


def serialize_sdk_object(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, (list, tuple)):
        return [serialize_sdk_object(item) for item in value]

    if isinstance(value, dict):
        return {key: serialize_sdk_object(item) for key, item in value.items()}

    if hasattr(value, "model_dump"):
        try:
            return serialize_sdk_object(value.model_dump(mode="json", warnings=False))
        except TypeError:
            return serialize_sdk_object(value.model_dump())

    if hasattr(value, "dict"):
        return serialize_sdk_object(value.dict())

    if hasattr(value, "to_dict"):
        return serialize_sdk_object(value.to_dict())

    if hasattr(value, "model_dump_json"):
        try:
            return json.loads(value.model_dump_json(warnings=False))
        except TypeError:
            return json.loads(value.model_dump_json())

    if hasattr(value, "json"):
        return json.loads(value.json())

    if hasattr(value, "__dict__"):
        return {
            key: serialize_sdk_object(item)
            for key, item in vars(value).items()
            if not key.startswith("_")
        }

    return str(value)
