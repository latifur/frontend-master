# Verification and bounded recovery

Run relevant existing lint, type, test and production-build commands from the correct package. Verify changed public behavior and nearby regressions. Inspect the diff for unrelated edits. Compare tokens, typography, alignment and component states with the actual project system.

For browser-dependent work:

1. Discover actual Playwright MCP tools. Use the project's normal local startup command and an available loopback port. Reuse a healthy existing server. Stop only a process you started. Prefer the headless isolated recipe.
2. Navigate to the affected route. Inspect the rendered state before selecting locators. Use project viewports or representative desktop 1440×900, tablet 768×1024 and mobile 390×844 when relevant. For a breakpoint bug also check both sides of the breakpoint.
3. Exercise relevant navigation, links, forms, buttons and dialogs with realistic input. Verify the resulting state. Check pending, empty and error cases when the project provides safe fixtures. Test keyboard order, visible focus, accessible names, contrast, zoom and touch targets. Check horizontal overflow and occlusion at each relevant viewport.
4. Inspect screenshots for visual changes and the console for errors when supported. An accessibility snapshot alone cannot verify contrast or overlap. Keep screenshot evidence scoped to the changed route and state. Use production build output, bundle sizes or comparable browser measurements for performance claims. Check loading, repeated renders, heavy assets and lazy boundaries when relevant.
5. Fix each scoped defect and repeat its failing steps plus nearby regressions. Bound repeated attempts at the same failure to two targeted retries unless new evidence changes the diagnosis. Continue independent checks. Report exact blockers, test methods and unverified behavior.

Before delivery, tie each requested outcome to a result, affected file or captured browser state. Separate passed, failed, blocked and inapplicable checks. A successful tools/list exchange verifies discovery. Browser verification requires a real rendered interaction.
