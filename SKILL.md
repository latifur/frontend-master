---
name: frontend-master
description: Use when building, refining, auditing or refactoring a frontend component, responsive page or dashboard and coordinating project design conventions, code intelligence and browser verification.
license: MIT
---

# Frontend Master

Establish the requested user-visible outcome, affected routes and evidence needed for completion. Work within the host's permissions. Proceed autonomously on ordinary scoped edits. Obtain approval for destructive, irreversible, production, credential-sensitive or major unrequested architectural changes.

1. **Discover.** Read applicable project instructions and reusable [project context](references/project-context.md). Identify the framework, lockfile, scripts, affected components, callers, tests, design tokens and existing DESIGN.md. Follow [code intelligence](references/code-intelligence.md) for targeted exploration.
2. **Route.** Classify scope as simple, medium, complex or critical. Select integrations by the actual decisions and checks the task needs. Honor the active project's .frontend-master.json disabled_integrations list when present. Use the [routing guide](references/orchestration.md) and consult relevant records in the [integration registry](references/integrations.json). Inspect the host's available skills, MCP tool schemas and versions before invoking anything. A configured server can still be offline.
3. **Implement or audit.** Follow the [design hierarchy](references/design.md) for visual decisions. For an audit-only request, deliver findings with locations, impact and reproduction evidence. For implementation, plan changes in proportion to risk, edit through the project's normal entry points and cover directly affected states.
4. **Verify and repair.** Use [quality gates and browser QA](references/quality.md) to select checks, run them, fix scoped defects and retest. State which checks ran, what passed, what failed and what remains blocked. Attribute every performance number to an actual measurement.
5. **Retain durable facts.** Update project-local context when findings will help future work. Report the changed behavior, checks, fallback methods and remaining limitations.

Host setup and diagnostics live in the [installation guide](README.md). Resolve bundled paths from this skill's directory and project paths from the active frontend project.
