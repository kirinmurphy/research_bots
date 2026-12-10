"""Stand-in agent CLI for tests: prints a canned answer and records the prompt."""
import os
import sys
from pathlib import Path

prompt = sys.stdin.read()
log = os.environ.get("FAKE_AGENT_PROMPT_LOG")
if log:
    Path(log).write_text(prompt)
sys.stdout.write(Path(os.environ["FAKE_AGENT_OUTPUT"]).read_text())
