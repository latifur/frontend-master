# frontend-master

A portable Agent Skill for building, refining and auditing frontend interfaces. Ask for the UI outcome in ordinary language. The agent inspects the project, selects relevant design and code-intelligence integrations, implements the change, and verifies affected behavior.

## Quick start

Use Python 3.11+ for the bundled utilities. The core skill can be installed offline. Recommended setup may download companion files. Run the examples from the unpacked skill directory. On systems where Python is named `python3`, substitute that command.

Choose your agent below. The first command previews setup, the second applies it, and the third checks that the installed skill is readable. Reload the agent’s skill catalog or open a fresh session before invoking it.

### Claude Code

```sh
python scripts/frontend_master.py setup --agent claude-code --scope user --mode recommended
python scripts/frontend_master.py setup --agent claude-code --scope user --mode recommended --apply
python scripts/frontend_master.py doctor --agent claude-code --require frontend-master
```

Invoke with `/frontend-master` in Claude Code. Check MCP connections with `/mcp`.

### Codex

```sh
python scripts/frontend_master.py setup --agent codex --scope user --mode recommended
python scripts/frontend_master.py setup --agent codex --scope user --mode recommended --apply
python scripts/frontend_master.py doctor --agent codex --require frontend-master
```

Invoke with `$frontend-master` in Codex. Check active MCP tools with `/mcp` where supported.

### Cursor

```sh
python scripts/frontend_master.py setup --agent cursor --scope user --mode recommended
python scripts/frontend_master.py setup --agent cursor --scope user --mode recommended --apply
python scripts/frontend_master.py doctor --agent cursor --require frontend-master
```

Select `frontend-master` from Cursor’s slash menu or ask for it by name. Check enabled tools in MCP settings.

### Google Antigravity

```sh
python scripts/frontend_master.py setup --agent antigravity --scope user --mode recommended
python scripts/frontend_master.py setup --agent antigravity --scope user --mode recommended --apply
python scripts/frontend_master.py doctor --agent antigravity --require frontend-master
```

Invoke with `/frontend-master` in Antigravity App or CLI, or ask for it by name. Check **Customizations → Installed → MCP Servers** in the App or `/mcp` in the CLI.

### Gemini CLI

```sh
python scripts/frontend_master.py setup --agent gemini --scope user --mode recommended
python scripts/frontend_master.py setup --agent gemini --scope user --mode recommended --apply
python scripts/frontend_master.py doctor --agent gemini --require frontend-master
```

Ask Gemini to use `frontend-master` and allow activation when prompted. Inspect discovery with `/skills list` and MCP tools with `/mcp desc`.

### Recommended and Custom modes

Recommended setup installs the core skill and selects Playwright MCP and Vercel Web Design Guidelines. It reuses discovered integrations in project and user scopes. If absent, it downloads the two Vercel skill files at a pinned revision and verifies their checksums. For Playwright, it uses the installed launcher or prepares a version-pinned npx launch when Node and npx are available. The host may fetch the package on first launch. Install a compatible browser if required by Playwright. Serena can help with existing codebases and CodeGraph can help with indexed projects. Enable them in Custom when relevant.

Custom setup installs the core and accepts one `--select` per desired integration. Omit selections for a core-only installation.

```sh
python scripts/frontend_master.py setup --agent cursor --project PATH --mode custom --select serena --select impeccable --with-skill REVIEWED_SKILL_PATH
```

Add `--apply` after reviewing the preview. Other companion skills can be copied from reviewed directories using `--with-skill`. Provision missing Serena and CodeGraph launchers using the commands below. Discover the available IDs with `setup --help`.

If setup sees a matching MCP entry under a different name, it preserves the configuration and reports **Needs verification**. In the host, verify that the active tools provide the expected capability. For a host-managed plugin or an alias the installer cannot identify, use `--already-available ID` after checking the host. Setup can create a new settings file. When one already exists, it prints the missing fragment for a manual merge and returns 2 on apply. A repeat setup preserves existing installations and avoids adding duplicate entries.

Installation choices control setup. To opt out of using an integration in the current project, add `--disable ID` on setup, or edit the `disabled_integrations` list in `.frontend-master.json`. For example, `{"disabled_integrations":["playwright"]}` makes the skill use its browser QA fallback. This preference applies to frontend-master routing. The host continues to manage its own tools and skills.

Custom setup accepts all agent IDs shown above. Use `--scope project --project PATH` for one project, or `--scope user` for personal discovery. The standalone `install` command provides offline core installation. For manual installation, unpack the release's frontend-master directory into the appropriate skill directory in the [compatibility table](references/compatibility.md).

## Use

- “Use frontend-master to create a responsive dashboard.”
- “Use frontend-master to improve this component's UX.”
- “Use frontend-master to audit accessibility.”
- “Use frontend-master to refactor this frontend feature.”

In Codex, use `$frontend-master` for explicit selection. Check the [host-specific invocation guide](references/compatibility.md) for the other clients.

## Architecture and routing

[SKILL.md](SKILL.md) is the canonical entry point. It links to scope classification, code exploration, design decisions, quality gates and persistent project context. The adapter files select installation paths, config formats and Serena contexts. [The registry](references/integrations.json) records source, installation, trigger, capability, priority, dependencies, fallback and verification for each integration. [The release manifest](manifest.json) controls exactly which files get installed and packaged.

| User need | Candidate |
|---|---|
| Establish missing visual foundations | Awesome DESIGN.md reference collection |
| Choose component and framework patterns | UI UX Pro Max |
| Set visual direction or motion | Taste Skill |
| Critique or refine a surface | Impeccable |
| Audit accessibility and interactions | Vercel Web Design Guidelines |
| Understand structural impact in an indexed project | CodeGraph |
| Inspect references or edit a symbol | Serena |
| Verify a rendered interaction or layout | Microsoft Playwright MCP |

The agent classifies complexity and interprets the request. The deterministic router takes explicit requirements and project evidence. Use `route layout browser --project PATH` for a small CSS correction or `route structure symbols accessibility browser --missing serena --project PATH` to inspect a fallback. Prefix these with `python scripts/frontend_master.py`. Reuse existing project tokens and documents. The [routing guide](references/orchestration.md) explains how to select the smallest adequate set.

## Add optional integrations

Use the official installation method in each [registry entry](references/integrations.json). Inspect the chosen version and its dependencies before installation. For local skills, an authorized installer run can also copy a reviewed, self-contained companion folder with `install --with-skill PATH`. Include its supporting references and scripts. Upstream installers can add provider features such as hooks beyond the portable skill directory. Review those separately. Awesome DESIGN.md is a reference library; use a relevant entry when creating a project's own design foundations.

For MCP servers, keep an existing working host configuration. On a fresh host, choose a reviewed exact release, provision it, then generate configuration for the selected servers. For example, after reviewing CodeGraph 1.0.1:

```sh
python scripts/frontend_master.py provision codegraph --version 1.0.1
python scripts/frontend_master.py provision codegraph --version 1.0.1 --apply
python scripts/frontend_master.py config --agent codex --scope user codegraph
```

`provision` runs npm for CodeGraph and Playwright, or uv for Serena. These commands modify the package manager's tool installation when applied. Check runtime requirements for that release. Playwright needs a compatible installed browser. Serena needs its language backend and initial setup. Select CodeGraph only for an existing project index. This package has no indexing step. [CodeGraph installation](https://github.com/colbymchenry/codegraph) · [Serena installation](https://oraios.github.io/serena/02-usage/010_installation.html) · [Serena clients](https://oraios.github.io/serena/02-usage/030_clients.html) · [Playwright installation and browser options](https://github.com/microsoft/playwright-mcp)

The [MCP template](templates/mcp.json) uses local executables on PATH, headless isolated Playwright and host-specific Serena context. For a fresh project:

```sh
python scripts/frontend_master.py config --agent cursor --project PATH playwright serena
python scripts/frontend_master.py config --agent cursor --project PATH playwright serena --apply
python scripts/frontend_master.py doctor --agent cursor --project PATH --probe
```

Configuration generation prints missing entries. With `--apply` it can create a new settings file. For existing settings it preserves the original bytes, emits the missing fragment and returns 2 if a merge is needed. Merge just the entries into the host's existing server map. Use the host editor for JSONC, custom profiles or managed settings. Existing same-name entries stay under user control. Use the host's supported launcher or an absolute executable if its process has a different PATH. Reload and inspect its active tools.

## Diagnostics

`doctor` reports local metadata and configured launchers. With `--probe` it starts recognized local stdio recipes in the specified trusted project, negotiates MCP and lists tools with a deadline. It checks the expected tool name. It preserves custom launchers, environment settings and remote transports for verification through the host. A matching MCP name alone gives insufficient evidence for a browser or semantic operation. [MCP initialization](https://modelcontextprotocol.io/specification/2025-03-26/basic/lifecycle)

| Status | Interpretation |
|---|---|
| READY | A runtime was located, skill metadata was read, or an MCP tool was observed by a live probe. The detail identifies the evidence. |
| MISSING | The inspected scope lacks the skill, entry or launcher. Check the host catalog and PATH. |
| MISCONFIGURED | A setting, protocol exchange, or expected tool failed validation. Inspect syntax, server logs, version and workspace. |
| UNSUPPORTED | The standalone probe cannot reproduce this host launch or transport. Inspect the host's active tool list and perform a scoped read. |
| OPTIONAL | A reference, disabled integration, unindexed project or unprobed configuration needs no immediate action. |

Use repeated `--require ID` flags to make a non-ready dependency fail a check. Otherwise the command reports the full inventory. If skill discovery differs, check the active host, trust, selected directory and catalog refresh. For a configured but unusable browser, verify its executable and local app URL. The agent records the precise blocker and continues independent checks.

## Project knowledge

The package holds global defaults and integration data. Durable project facts belong in the application's existing documentation. `context --project PATH --apply` creates [PROJECT_CONTEXT.md](templates/PROJECT_CONTEXT.md) when absent. Record checked architecture, conventions, dependencies, tests and decisions. Update only stale sections in existing documents. For a project that needs new design foundations, start with the [design template](templates/DESIGN.md).

## Test and distribute

```sh
python -B scripts/frontend_master.py validate
python -B -m unittest discover -s tests -v
python -B scripts/frontend_master.py package dist/frontend-master.zip
```

Validation checks skill metadata, referenced files, adapter output and registry completeness. Tests cover routing for small fixes, new components, dashboard redesigns, accessibility, missing servers and design-system precedence. The lifecycle tests use temporary installations for all supported hosts, repeat installation, preserve settings and validate the release. Protocol tests use a local fixture server, including pagination, disconnect and timeout. These tests exercise infrastructure. A host session and a real browser supply separate behavioral evidence.

To replay browser QA, run `python -m http.server 8000 --bind 127.0.0.1 --directory tests/fixtures` and open the loopback root in Playwright MCP. At 1440×900, 768×1024 and 390×844, search for “navbar” with the keyboard, then an unknown component using the button. Verify the found and empty results, tab order, responsive form direction and absence of horizontal overflow. Use the [QA guide](references/quality.md) for real project flows.

## Updates, security and limitations

The original frontend-master files are available under the [MIT License](LICENSE). Companion integrations are distributed by their respective upstream projects.

Review release changes, run validation and tests, and build a fresh archive under a new name. To update an installed tree whose files differ, move it to a backup outside skill discovery, install the new release, then review and reapply local changes. Compiler caches and other workspace files are excluded from distribution by the manifest. Optional integrations follow their own versioning and licensing.

Keep project instructions and credentials separate. Review installed packages, companion files and scripts before authorizing execution. Use a trusted project and PATH for live probes. The setup commands preserve host approval controls. Keep keys in the host's secret mechanism. Never place them in registry records, templates or project context.

Skill routing depends on the invoking model and available tools. A standalone doctor cannot see every managed plugin, host permission or inherited setting. Interactive checks on each target agent remain appropriate after installation. File publication uses exclusive rename on Windows and hard links on POSIX. Hosts without Python can use the skill through manual installation.
