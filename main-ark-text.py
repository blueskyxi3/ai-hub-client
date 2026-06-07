import os
from volcenginesdkarkruntime import Ark

# client = Ark(
#     base_url='<your-ark-base-url>',
#     api_key=os.getenv("ARK_API_KEY", "<your-ark-api-key>"),
# )
client = Ark(
    base_url='<your-ark-base-url>', # e.g. http://localhost:8080/v1
    api_key='sk-local',
)

completion = client.chat.completions.create(
    # Replace with Model ID .
    model = "doubao-seed-1-8-251228",
    messages = [
        {"role": "user", "content": "Hello,who are you!"},
    ],
    stream = False,
)
print(completion.choices[0].message.content)
