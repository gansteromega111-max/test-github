import re


def split_sentences(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []
    parts = re.split(r"(?<=[.!?])\s+", normalized)
    return [s.strip() for s in parts if s.strip()]


if __name__ == "__main__":
    raw_text = """
    He jests at scars.   That never felt a wound!  Hello, friend!   Are you OK?
    """
    sentences = split_sentences(raw_text)
    for s in sentences:
        print(s)
    print(f"Предложений в тексте: {len(sentences)}")