# Changing the tool

- `bin/research` is one Python file using only the standard library, compatible with Python 3.9. Keep it that way.
- Two modes, on purpose:
  - **Scripted steps** (`ingest`, `rank`): repeatable and checkable. The script builds each prompt from `agents/RULES.md`, the agent's `AGENTS.md` and the input, runs it in an empty folder with no tools, and writes every output file itself.
  - **Navigation** (`ask`): open-ended questions. The CLI runs in this folder with read-only tools, starts from the `AGENTS.md` map, and opens what it needs. The script saves the answer.
- Nothing tool-specific belongs outside `runners.json`.
- `findings/`, `TOPICS.md` and `GOALS.md` are research data: change them through `bin/research` or by the owner's hand.
- Run `python3 -m unittest discover -s tests` after changing the script. Tests never call a model or the network.
