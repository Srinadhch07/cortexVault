import re
import tiktoken

# choose tokenizer close to your model
tokenizer = tiktoken.get_encoding("cl100k_base")


def count_tokens(text):
    return len(tokenizer.encode(text))

def split_into_sentences(text):
    # simple but strong sentence split
    return re.split(r'(?<=[.!?])\s+', text)

def universal_chunk(text,  max_tokens=300,  overlap_tokens=40):

    #Normalize text
    text = re.sub(r'\n+', '\n', text)
    text = text.strip()
    sections = re.split(r'\n(?=[A-Z][A-Za-z0-9 ,&\-]{3,}\n)', text)

    chunks = []

    for section in sections:
        paragraphs = section.split("\n\n")
        current_chunk = ""
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            if count_tokens(current_chunk + " " + para) <= max_tokens:
                current_chunk += "\n\n" + para
            else:
                sentences = split_into_sentences(para)
                for sentence in sentences:
                    if count_tokens(current_chunk + " " + sentence) <= max_tokens:
                        current_chunk += " " + sentence
                    else:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        current_chunk = sentence
        if current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = ""

    #overlap (token-based safe overlap)
    final_chunks = []
    for i in range(len(chunks)):
        chunk = chunks[i]

        if i > 0:
            prev_tokens = tokenizer.encode(chunks[i-1])
            overlap_text = tokenizer.decode(prev_tokens[-overlap_tokens:])
            chunk = overlap_text + "\n\n" + chunk

        final_chunks.append(chunk.strip())

    return final_chunks
