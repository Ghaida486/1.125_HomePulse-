"""Store an EIA key locally using hidden input; never echo it or upload it."""
from getpass import getpass
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    dest = ROOT/".env.local"
    if dest.exists():
        raise SystemExit(".env.local already exists. Update EIA_API_KEY in that ignored local file.")
    key = getpass("EIA API key (hidden): ").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", key):
        raise SystemExit("The key format was not accepted; no file was written.")
    fd, name = tempfile.mkstemp(dir=ROOT, prefix=".eia-key-")
    temp = Path(name)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w") as stream:
            stream.write("EIA_API_KEY="+key+"\n")
        # Exclusive destination prevents overwriting an existing configuration.
        os.link(temp, dest)
    finally:
        temp.unlink(missing_ok=True)
    print("Saved locally in ignored .env.local. The key was not printed or uploaded.")


if __name__ == "__main__":
    main()
