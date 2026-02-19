import re

def clean_text(text: str) -> str:
    # Normalize unicode artifacts
    text = text.encode("utf-8", "ignore").decode("utf-8")
    #  Replace weird PDF symbols
    text = re.sub(r"[•●■◆▶]", " ", text)
    #  Keep only safe characters
    text = re.sub(r"[^a-zA-Z0-9@.\-+,\n ]", " ", text)
    #  Normalize newlines
    text = re.sub(r"\n+", "\n", text)
    #  Remove extra spaces
    text = re.sub(r"[ ]+", " ", text)
    #  Strip leading/trailing whitespace
    text = text.strip()
    #  Lowercase for consistency
    text = text.lower()
    return text
