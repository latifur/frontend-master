# Host compatibility

The adapters target native local skill discovery. In each directory below, install the entire frontend-master folder. Configurations use the host's documented stdio server map. Desktop-managed plugins, workspace policy, version differences and trust settings can affect what a session actually exposes.

| Host | Project / user skill directories | MCP settings and inspection | Invocation and source |
|---|---|---|---|
| Claude Code | `.claude/skills/` / `~/.claude/skills/` | Project `.mcp.json`, user `~/.claude.json`, JSON `mcpServers`. Use `/mcp` and host tool search. | Natural language or `/frontend-master`. [Skills](https://code.claude.com/docs/en/skills) · [MCP](https://code.claude.com/docs/en/mcp) |
| Cursor | `.cursor/skills/` / `~/.cursor/skills/` | Project or user `.cursor/mcp.json`, JSON `mcpServers`. Check the enabled tools in MCP settings. | Natural language or select the skill from the slash menu. [Skills](https://cursor.com/docs/context/skills) · [MCP](https://cursor.com/guides/coding-agent-mcp) |
| Codex | `.agents/skills/` / `~/.agents/skills/` | Trusted project `.codex/config.toml` or user `~/.codex/config.toml`, TOML `[mcp_servers.NAME]`. User config honors CODEX_HOME. Inspect the active session via `/mcp` where supported. | Natural language or `$frontend-master`. [Skills](https://learn.chatgpt.com/docs/build-skills) · [MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) |
| Gemini CLI | `.gemini/skills/` / `~/.gemini/skills/` | Project or user `.gemini/settings.json`, JSON `mcpServers`. Inspect with `/mcp desc`. | Request the skill by name. Gemini offers activation and may ask for consent. Use `/skills list` or `/skills reload`. [Skills](https://geminicli.com/docs/cli/skills/) · [MCP](https://geminicli.com/docs/tools/mcp-server/) |
| Google Antigravity | `.agents/skills/` / `~/.gemini/config/skills/` | Project `.agents/mcp_config.json`, user `~/.gemini/config/mcp_config.json`, JSON `mcpServers`. Inspect through the App's Customizations or the CLI's `/mcp`. | Ask for the skill by name or use `/frontend-master` in the App and CLI. [Skills](https://antigravity.google/docs/skills/) · [MCP](https://antigravity.google/docs/mcp/) |

Use the active frontend package as the project argument, or the appropriate discovery root for a monorepo. The command-line doctor checks the named project and user directories. Host catalogs can also include ancestor scopes, extensions, aliases, organization policies and disabled tools. The host's live list establishes which capabilities an agent can call. Hosts with custom settings paths can consume a generated fragment manually.

Other compatible agents can load the directory using their documented discovery mechanism or read SKILL.md explicitly. Supply their own MCP configuration. The bundled adapters share the same instructions. [Agent Skills specification](https://agentskills.io/specification)
