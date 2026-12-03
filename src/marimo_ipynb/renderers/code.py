def _code_fence(source, language=""):
    """Choose a fence longer than any backtick run in the source."""
    import re

    longest = max((len(run) for run in re.findall(r"\x60+", source)), default=0)
    fence = "\x60" * max(3, longest + 1)
    return f"{fence}{language}\n{source}\n{fence}"
