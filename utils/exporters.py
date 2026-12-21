import json


def export_as_txt(pages: list[dict]) -> str:
    """Format extracted pages into a plain text document."""
    return "\n\n".join(f"--- Page {p['page']} ---\n{p['text']}" for p in pages)


def export_as_markdown(pages: list[dict], title: str = "Extracted Document") -> str:
    """Format extracted pages into a structured Markdown document."""
    sections = [f"# {title}\n"]
    for p in pages:
        sections.append(f"## Page {p['page']}\n\n{p['text'].strip()}")
    return "\n\n---\n\n".join(sections)


def export_as_json(pages: list[dict], filename: str) -> str:
    """Serialize extracted pages and metadata into a formatted JSON string."""
    payload = {
        "filename": filename,
        "total_pages": len(pages),
        "pages": [
            {
                "page": p["page"],
                "word_count": len(p["text"].split()),
                "char_count": len(p["text"]),
                "text": p["text"],
            }
            for p in pages
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
