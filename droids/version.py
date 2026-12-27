"""The versions of a droid, one folder each in parts/<droid>: 1, 2, 3. part.py makes sections in the newest one only.

    python3 version.py hask        starts the next one, as a copy of the newest
"""

import subprocess
import sys
from pathlib import Path


def newest(droid):
    """Its folder; the first one if there is none yet."""
    return droid / str(max((int(one.name) for one in droid.glob("*") if one.name.isdigit()), default=1))


if __name__ == "__main__":
    last = newest(Path(__file__).resolve().parent / "parts" / sys.argv[1])
    new, half = last.with_name(str(int(last.name) + 1)), last.with_name("new")
    subprocess.run(["cp", "-a", "--reflink=auto", last, half], check=True)          # takes no room until something in it changes
    (half / "name").unlink(missing_ok=True)                      # what the user called the other one, in the viewer
    half.rename(new)                                             # the viewer only ever sees a whole one
    print("Version", new.name)
