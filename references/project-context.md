# Project-local knowledge

Look for project instructions, an existing context or architecture document, package manifest, lockfile, relevant framework configuration and nearby tests. Verify versions against the lockfile or runtime. Reuse current facts. In a monorepo record the affected package and command working directory.

Follow the project's existing documentation convention. Otherwise use PROJECT_CONTEXT.md in its root. The command `python scripts/frontend_master.py context --project PATH --apply` creates a starter only if absent. Fill it with checked facts and remove unused prompts. For later changes, edit the relevant section in place. Store the source of each durable decision and the verification date or revision. Keep ephemeral tool logs, credentials, tokens, private environment values and personal machine paths out of shared context.

Match the stack: respect React component boundaries, Next.js server/client conventions, Vue/Nuxt composables and rendering mode, Angular DI and template conventions, or Svelte's installed reactivity APIs. For other frameworks, inspect the nearest comparable implementation. Record build, lint, type and test commands that actually exist.
