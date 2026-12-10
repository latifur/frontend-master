# Code intelligence

Check for a .codegraph/ directory at the repository root before searching for code. In an indexed repository, prefer the installed CodeGraph explore tool or `codegraph explore "component and callers"`. Use the node tool only if advertised or `codegraph node <symbol-or-file>` for a specific definition. Match the provider against the registry. Index creation is the user's decision.

For semantic work, inspect Serena's current server instructions, active project, language support and tools. Use symbol overview and reference lookup to narrow a change. Read the affected body and callers before a symbol-aware edit, then inspect the diff. For plain CSS, templates or unsupported languages, read the relevant component and styles directly.

If a selected server is missing, identify the lost operation and use the project's language service, targeted rg search, or existing tests. Reuse results until a change invalidates them. Verify impact across component exports, routes, shared tokens and public props.
