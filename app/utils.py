import re
from typing import Optional


def slugify(name: str, prefix: Optional[str] = "org") -> str:
    safe = re.sub(r"[^a-zA-Z0-9]+", "_", name.lower()).strip("_")
    safe = safe or "default"
    return f"{prefix}_{safe}"
