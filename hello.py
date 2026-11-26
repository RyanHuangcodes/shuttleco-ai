import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
msg = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=200,
    messages=[{"role": "user", "content": "Say hi to ShuttleCo in one sentence."}],
)
print(msg.content[0].text)
