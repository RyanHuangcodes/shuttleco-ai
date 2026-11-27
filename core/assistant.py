# This is the assistant's brain. Every interface calls answer()

import anthropic
from dotenv import load_dotenv

from core.rag import format_context, retrieve

load_dotenv()

client = anthropic.Anthropic()


def answer(message, history, config):
    """Return (reply, chunks_used)"""
    # use retrieve() to get the most relevent chunks of information
    chunks = retrieve(message, config["collection"], k=config["top_k"])

    # Make the first half of the prompt with the role, rules, and document information
    system = (
        config["system_prompt"]
        + "\n\n## Company information\n"
        + format_context(chunks)
    )

    response = client.messages.create(
        model=config["model"],
        max_tokens=1024,
        system=system,
        messages=history + [{"role": "user", "content": message}],
    )
    # response.content can hold several blocks (e.g. thinking, then text);
    # keep only the text blocks, which are the actual answer

    # Essentially, if it thinks [0] becomes it private reasoning and we must return [1]
    reply = "".join(block.text for block in response.content if block.type == "text")
    return reply, chunks
