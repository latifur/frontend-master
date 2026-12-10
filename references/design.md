# Design decisions

Resolve conflicts in this order: explicit user intent, correctness and safety, accessibility, project architecture and conventions, existing design rules and tokens, UI UX Pro Max suggestions, Taste calibration, then Impeccable refinements. Preserve applicable safety and accessibility requirements when negotiating an incompatible request.

Inspect DESIGN.md, CSS variables, theme providers, component variants and existing screens. Map each proposed change to an existing token or component first. When a real foundation is missing and the task warrants defining it, use the [design template](../templates/DESIGN.md) to document the smallest coherent set. Use Awesome DESIGN.md as a reference for how to describe decisions. Select values from the project's content and brand.

Use UI UX Pro Max when choosing a pattern for this framework. Use Taste for an unresolved decision about density, visual personality or motion. Preserve reduced-motion behavior. For Impeccable, read the installed version's action list and apply a supported operation only to the affected surface. Remove decoration that obscures hierarchy or affordances. Use Vercel's installed guideline source for an accessibility or interaction review.
