"""Match project paths against globs such as src/**/*.ts or *.{ts,vue}."""

import re
from collections.abc import Callable

# Longer tokens first
TOKENS = re.compile(r"\*\*/|\*\*|\*|\?|\[[^\]/]+\]|.", re.DOTALL)
WILDCARDS = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}


def compile_glob(glob: str) -> Callable[[str], bool]:
    """A glob without a slash matches the file name in any folder. A final /* covers subfolders too."""
    glob = glob.strip().replace("\\", "/").removeprefix("./")
    if "/" not in glob:
        glob = f"**/{glob}"
    if glob.endswith("/*"):
        glob += "*"
    pattern = re.compile(_to_regex(glob), re.IGNORECASE | re.DOTALL)
    return lambda path: pattern.fullmatch(path) is not None


def _to_regex(glob: str) -> str:
    has_braces = _is_balanced(glob)
    depth = 0
    parts = []
    for token in TOKENS.findall(glob):
        if has_braces and token in "{}":
            depth += 1 if token == "{" else -1
            parts.append("(?:" if token == "{" else ")")
        elif token == "," and depth:
            parts.append("|")
        else:
            parts.append(WILDCARDS.get(token) or _literal(token))
    return "".join(parts)


def _literal(token: str) -> str:
    if len(token) == 1:
        return re.escape(token)
    # Character class: [!a] means "not a"
    body = token[1:-1]
    negate = "^" if body[0] == "!" and len(body) > 1 else ""
    chars = re.sub(r"([\\\[\]^&~|])", r"\\\1", body[1:] if negate else body)
    try:
        re.compile(f"[{negate}{chars}]")
    except re.error:
        return re.escape(token)
    return f"[{negate}{chars}]"


def _is_balanced(glob: str) -> bool:
    depth = 0
    for token in TOKENS.findall(glob):
        depth += (token == "{") - (token == "}")
        if depth < 0:
            return False
    return depth == 0
