#!/usr/bin/env python3
"""Stand-in for yt-transcript-cli: writes a fixed transcript for the requested video."""
import re
import sys
from pathlib import Path

args = sys.argv[1:]
out_dir = Path(args[args.index("-o") + 1])
vid = re.search(r"v=([A-Za-z0-9_-]{11})", args[-1]).group(1)
path = out_dir / f"transcript_{vid}.txt"
path.write_text(
    "so today we look at durable workflows and honestly you do not need a job queue "
    "if your workflow engine persists every step the retries come for free\n"
)
print(path)
