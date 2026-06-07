import os
from openai import OpenAI

# client = OpenAI(
#     base_url='<your-ark-base-url>',
#     api_key="<your-ark-api-key>"
# )
# client = OpenAI(
#     base_url='<your-ark-base-url>',
#     api_key="<your-ark-api-key>"
# )
client = OpenAI(
    base_url='http://localhost:8080/v1', # replace with your Ark base URL
    api_key='sk-local',
)
response = client.responses.create(
    model="doubao-seed-1-8-251228",
    input=[
        {
            "role": "user",
            "content": [
                {
                    "type": "input_text",
                    "text": "who are you? Please answer in Chinese."
                },
            ],
        }
    ]
)

print(response)