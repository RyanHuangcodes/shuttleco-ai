"""Load a companies documents into Chroma.
usage from project folder: uv run python -m scripts.ingest shuttleco
Re-run it whenever the documents change."""

import re
import sys
from pathlib import Path

import yaml

from core.rag import get_client

# One Time done


def chunk_markdown(text, source):
    """Turn markdown document into chunks. seperate by each heading in the doc"""
    title = next(
        (line[2:].strip() for line in text.splitlines() if line.startswith("# ")),
        source,
    )  # this looks through every line for a heading
    sections = re.split(
        r"\n(?=#{2,3} )", text
    )  # cut just before each ## or ### heading # cut the text at every time it finds

    # loop through each chunk and find the heading
    chunks = []
    current_h2 = ""
    for i, section in enumerate(sections):
        section = section.strip()
        first_line = section.splitlines()[0]

        # get the section's name and keep the parent heading for ### sections
        # ex. so "Covered" under "Shoes" becomes "Shoes > Covered"
        if first_line.startswith("## "):
            current_h2 = first_line[3:].strip()
            heading = current_h2
        elif first_line.startswith("### "):
            heading = f"{current_h2} > {first_line[4:].strip()}"
        else:
            heading = title

        if len(section.split()) < 8:  # skip near-empty bits, like a heading on its own
            continue

        # Now build the chunk with the label on top
        label = title if heading == title else f"{title} > {heading}"
        chunks.append(
            {
                "id": f"{source}#{i}",
                "text": f"{label}\n\n{section}",  # the label gives each chunk context
                "source": source,
                "section": heading,
            }
        )
    return chunks


def main():
    org = sys.argv[1] if len(sys.argv) > 1 else "shuttleco"
    with open(f"orgs/{org}/config.yaml") as f:
        config = yaml.safe_load(f)

    client = get_client()
    # Start fresh so deleted or edited sections don't linger
    try:
        client.delete_collection(config["collection"])
    except Exception:
        pass  # first run: nothing to delete
    collection = client.create_collection(config["collection"])

    all_chunks = []
    for path in sorted(Path(config["docs_dir"]).glob("*.md")):
        chunks = chunk_markdown(path.read_text(), path.name)
        print(f"{path.name}: {len(chunks)} chunks")
        all_chunks.extend(chunks)

    # Chroma embeds each chunk automatically when it's added
    collection.add(
        ids=[c["id"] for c in all_chunks],
        documents=[c["text"] for c in all_chunks],
        metadatas=[
            {"source": c["source"], "section": c["section"]} for c in all_chunks
        ],
    )
    print(f"Stored {len(all_chunks)} chunks in collection '{config['collection']}'")


if __name__ == "__main__":
    main()
