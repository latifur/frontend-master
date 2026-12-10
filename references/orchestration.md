# Routing by requirement

First classify the change. Simple means a local alignment, style or small accessibility fix. Medium means a component, form, responsive improvement or bounded feature. Complex means a page, dashboard, design system or interdependent feature. Critical means a breaking contract, sensitive behavior or major refactor. Record dependencies, affected consumers and rollback options for critical changes. Complexity sets planning depth.

Translate the task into observable needs. The registry's `need` field selects candidates. The portable helper can make the same selection, e.g. `python scripts/frontend_master.py route layout browser --project PATH` from the skill directory. It returns candidate IDs and fallbacks. The agent owns task interpretation. Confirm capabilities from the session before use. `--missing ID` excludes an unavailable candidate. `--existing-design` includes brand foundations found outside root DESIGN.md.

| Task | Typical decision and evidence |
|---|---|
| Align a mobile navbar | Locate the owner, reuse its spacing token and verify the breakpoint. Select layout and browser. Add symbols if locating the owner needs semantic lookup. |
| Add a search form | Trace the call site, reuse controls, implement labels, pending/error/empty states and verify submission and focus. Select symbols, accessibility and browser. |
| Redesign a dashboard | Trace shared components; decide which existing foundations carry through. Add patterns, direction or polish only for unresolved design decisions. Test affected layouts and interactions. |
| Audit accessibility | Select accessibility and browser; report reproducible findings, severity and affected location. Keep audit scope read-only unless fixes are requested. |
| Refactor shared navigation | Select structure in an indexed repo and symbols for references. Keep contracts stable and rerun affected routes. |

A source in the registry is discoverable even without a local installation. Activate only if the need, project prerequisites and relevant session capabilities all exist. Use the recorded fallback if a capability fails. Preserve the original delivery scope when substituting tools.
