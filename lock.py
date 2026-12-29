"""Write requirements.txt from the packages installed in this environment."""

import subprocess
import sys
from pathlib import Path


def main() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pip", "freeze", "--exclude-editable"],
        capture_output=True,
        text=True,
        check=True,
    )
    target = Path("requirements.txt")
    target.write_text(result.stdout, encoding="utf8", newline="\n")
    print(f"wrote {len(result.stdout.splitlines())} pinned packages")


if __name__ == "__main__":
    main()
