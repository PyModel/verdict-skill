# Contributing

## Fix the skill in verdict-mcp

`skills/verdict/` is a copy of the skill in [verdict-mcp](https://github.com/PyModel/verdict-mcp)
(`packages/verdict-mcp/skills/verdict/`). Open the fix there. A pull request that edits `skills/verdict/` here
fails CI, because the copy must match the release it pins.

## Move to a new verdict-mcp release

1. Set the new version in `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and `plugin.json`.
2. Copy the skill from that release:

   ```bash
   python3 scripts/sync_skill.py
   ```

3. Read the diff of `skills/verdict/`, then open a pull request.

## Before you open a pull request

```bash
python3 scripts/check_configs.py
python3 -m unittest discover -s tests -v
python3 scripts/sync_skill.py --check
```

`sync_skill.py --check` downloads the pinned package with `npm pack`, so it needs Node and network access.
