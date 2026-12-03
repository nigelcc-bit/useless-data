"""Embed each indicator's .pine file into its README between CODE markers.

The .pine file is the source of truth. After editing one, run:
    python tradingview-indicators/build_readmes.py
Run with --check to fail (exit 1) if any README is out of sync.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAT = re.compile(r"(<!-- CODE:START (\S+) -->\n)(.*?)(<!-- CODE:END -->)", re.S)


def render(readme: Path) -> str:
    text = readme.read_text()

    def sub(m):
        code = (readme.parent / m.group(2)).read_text().rstrip("\n")
        return f"{m.group(1)}```pinescript\n{code}\n```\n{m.group(4)}"

    return PAT.sub(sub, text)


def main() -> int:
    check = "--check" in sys.argv
    stale = []
    for readme in sorted(ROOT.glob("*/README.md")):
        new = render(readme)
        if new != readme.read_text():
            stale.append(readme.relative_to(ROOT))
            if not check:
                readme.write_text(new)
    if check and stale:
        print("Out of sync:", *stale, sep="\n  ")
        return 1
    print("updated" if stale and not check else "in sync", len(stale))
    return 0


if __name__ == "__main__":
    sys.exit(main())
