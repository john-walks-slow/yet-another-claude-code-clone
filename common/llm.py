from functools import partial
from .env import env
from anthropic import Anthropic

anthropic_client = Anthropic(
    auth_token=env.ANTHROPIC_API_KEY,
    base_url=env.ANTHROPIC_BASE_URL,
)

create_messages = partial(
    anthropic_client.messages.create,
    model=env.ANTHROPIC_MODEL,
    max_tokens=8000,
    stream=False,
)


def test_llm(prompt: str):
    res = create_messages(messages=[{"role": "user", "content": prompt}])
    for block in res.content:
        if block.type == "text":
            print(f"{[block.type]} {block.text}\n")


if __name__ == "__main__":
    test_llm("hi")
