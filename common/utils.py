def wrap(tag: str, content):
    return f"<{tag}>{content}</{tag}>"


def wrap_exception(e: Exception):
    caught = any(arg is True for arg in e.args)
    return wrap("exception" if caught else "uncaught_exception", str(e))


def elipsis(s: str, max_length=10):
    if len(s) < max_length:
        return s
    return s[0:max_length] + "..."


def dict_repr_short(d: dict[str, object]):
    return ",".join(f"{k}: {elipsis(str(v))}" for (k, v) in d.items())
