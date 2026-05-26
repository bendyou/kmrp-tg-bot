def split_long_message(text: str, max_length: int = 4000) -> list[str]:
    parts = []
    while len(text) > max_length:
        split_pos = text.rfind("\n\n", 0, max_length)
        if split_pos == -1:
            split_pos = max_length
        parts.append(text[:split_pos].strip())
        text = text[split_pos:].strip()
    parts.append(text)
    return parts
