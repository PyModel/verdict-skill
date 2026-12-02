<p align="center">
  <a href=".github/workflows/checks.yml"><img src="https://github.com/PyModel/verdict-skill/actions/workflows/checks.yml/badge.svg" alt="Checks"></a>
  <a href=".github/workflows/plugin-load-check.yml"><img src="https://github.com/PyModel/verdict-skill/actions/workflows/plugin-load-check.yml/badge.svg" alt="Plugin loads"></a>
  <a href="https://www.npmjs.com/package/@pymodel/verdict-mcp"><img src="https://img.shields.io/npm/v/%40pymodel%2Fverdict-mcp?label=verdict-mcp&logo=npm&logoColor=white&color=CB3837" alt="verdict-mcp on npm"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://modelcontextprotocol.io"><img src="https://img.shields.io/badge/MCP-compatible-6E56CF" alt="MCP compatible"></a>
</p>

# Verdict skill

The agent skill for [verdict-mcp](https://github.com/PyModel/verdict-mcp): when to call each of its twelve
judgment tools, how to read the calibrated probabilities they return, and when exact code beats a judgment.
It installs as a plugin in Claude Code, Codex, and Antigravity CLI, or as a plain `SKILL.md` folder anywhere else.

verdict-mcp gives an agent typed judgments about text by meaning: screen untrusted content, verify claims
against evidence, gate a "done" claim on real test output, find, rerank, classify, decide, compare, extract,
and audit. The tools advise. This skill teaches the agent to enforce the policy around them: call the guardrails
even when the answer looks obvious, batch, treat `review` and `invalid_response` as unresolved, and never let a
verdict alone authorize a destructive action.

## Contents

- [Before you install: the MCP server](#before-you-install-the-mcp-server)
- [Install](#install)
- [What is inside](#what-is-inside)
- [Where the skill comes from](#where-the-skill-comes-from)
- [License](#license)

## Before you install: the MCP server

The skill teaches the `verdict_*` tools; the tools come from the verdict-mcp server. Register it with your agent
first, pointed at a Jev-compatible endpoint such as the [Verdict app](https://github.com/PyModel/verdict) on this Mac.
The URL carries the full route (`/v1/systemone` or `/v1/decisions`), and the app's menu shows the port.

Claude Code:

```bash
claude mcp add verdict --scope user --env JEV_API_BASE_URL=http://127.0.0.1:8012/v1/systemone -- npx -y @pymodel/verdict-mcp
```

Codex:

```bash
codex mcp add verdict --env JEV_API_BASE_URL=http://127.0.0.1:8012/v1/systemone -- npx -y @pymodel/verdict-mcp
```

Other clients, a source checkout, and every environment variable:
[verdict-mcp install guide](https://github.com/PyModel/verdict-mcp#install).

## Install

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add PyModel/verdict-skill
```

```bash
claude plugin install verdict@verdict
```

The skill loads on its own when a judgment by meaning decides the next step. To load it by hand, type:

```
/verdict:verdict
```

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add PyModel/verdict-skill
```

```bash
codex plugin add verdict@verdict
```

Start a new thread. Codex loads the skill when the task matches. To load it by hand, type:

```
$verdict:verdict
```

</details>

<details>
<summary><strong>Antigravity CLI</strong></summary>

```bash
agy plugin install https://github.com/PyModel/verdict-skill
```

Check that it installed:

```bash
agy plugin list
```

Start a new session. Antigravity CLI loads the skill when the task matches. To load it by hand, type:

```
/verdict:verdict
```

</details>

<details>
<summary><strong>Any other agent that reads SKILL.md</strong></summary>

Copy the `skills/verdict/` folder into your agent's skills folder. Keep the whole folder: `SKILL.md` links to
`reference/tools.md` beside it.

</details>

## What is inside

| Path | What it is |
|---|---|
| [`skills/verdict/SKILL.md`](skills/verdict/SKILL.md) | The skill: which tool fits which job, the ten rules, reading the numbers, diagnosing a wrong judgment |
| [`skills/verdict/reference/tools.md`](skills/verdict/reference/tools.md) | Every tool's arguments, outputs, defaults, limits, and failure modes |
| [`skills/verdict/agents/openai.yaml`](skills/verdict/agents/openai.yaml) | The Codex agent card |
| `.claude-plugin/`, `.codex-plugin/`, `plugin.json` | Plugin manifests for Claude Code, Codex, and Antigravity CLI |
| `scripts/check_configs.py` | Manifests agree, frontmatter and links hold, no key-shaped strings |
| `scripts/sync_skill.py` | Copies the skill from the pinned verdict-mcp release, or checks that it matches |

## Where the skill comes from

The skill ships inside the `@pymodel/verdict-mcp` npm package, and that package is its source of truth. This
repository packages the same files as a plugin. The plugin version equals the verdict-mcp version it was copied
from, and CI fails if `skills/verdict/` differs by a byte from that release.

To fix a fact in the skill, change it in [verdict-mcp](https://github.com/PyModel/verdict-mcp), then sync here
after the release. [CONTRIBUTING.md](CONTRIBUTING.md) has the steps.

## License

MIT. © 2026 PyModel LLC. See [LICENSE](LICENSE).
