"""Generate local credentials once. Never replace an existing configuration."""
from pathlib import Path
from secrets import token_hex

root = Path(__file__).resolve().parent
template = (root / ".env.example").read_text(encoding="utf-8")
with (root / ".env").open("x", encoding="utf-8") as output:
    for line in template.splitlines():
        if line.endswith("="):
            line += token_hex(32)
        print(line, file=output)
