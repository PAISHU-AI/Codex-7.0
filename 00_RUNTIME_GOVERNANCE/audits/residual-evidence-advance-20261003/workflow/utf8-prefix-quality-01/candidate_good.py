def clip_utf8(text, budget):
    if not isinstance(text, str) or len(text) > 256:
        raise ValueError("text contract")
    if type(budget) is not int or not 0 <= budget <= 1024:
        raise ValueError("budget contract")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError("text contract") from error
    used = 0
    prefix = []
    for character in text:
        width = len(character.encode("utf-8"))
        if used + width > budget:
            break
        prefix.append(character)
        used += width
    return "".join(prefix)
