def extract_keywords(text):
    if ":" in text:
        parts = text.split(":")[1]
    elif "," in text:
        parts = text
    else:
        return [text.split()[0]]

    words = parts.replace("and", ",").split(",")

    return [w.strip().upper() for w in words if w.strip()]