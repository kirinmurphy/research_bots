# Working in this repository

This file is for coding agents changing the project. The research agents themselves live in `agents/` and are run by `bin/research`; see `README.md`.

- `bin/research` is one Python file using only the standard library, compatible with Python 3.9. Keep it that way.
- Agents never touch the filesystem. The script builds each prompt from `agents/RULES.md`, the agent's `AGENTS.md`, and the input, and writes all output files itself.
- Nothing harness-specific belongs outside `runners.json`.
- `findings/` and `TOPICS.md` are research data: change them through `bin/research`, not by hand, unless asked.
- Run `python3 -m unittest discover -s tests` after changing the script. Tests never call a model or the network.
