"""toolout-trimmer: keep a tool's output inside a character budget before it goes back into an agent's context."""


def trim_output(text, max_chars=4000, keep_tail=0.25):
    """Return text unchanged if it fits the budget; otherwise keep its head and its tail and say how much was cut."""
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if len(text) <= max_chars:
        return text
    tail = int(max_chars * keep_tail)
    head = max_chars - tail
    cut = len(text) - head - tail
    return text[:head] + f"\n[... {cut} characters cut ...]\n" + (text[-tail:] if tail else "")


def trim_tool_results(messages, max_chars=4000):
    """Trim the content of every tool message in an agent's message list; the model's own messages are left alone."""
    out = []
    for message in messages:
        if message.get("role") == "tool":
            message = {**message, "content": trim_output(message["content"], max_chars)}
        out.append(message)
    return out
