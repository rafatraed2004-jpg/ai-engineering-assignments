# Link shortener

The selected task is click counting. A database column records visits, the redirect increments the count, and the stats endpoint reads it. Existing databases receive the new column on startup. The tests check zero visits, two redirects, and an unknown code.

AGENTS.md holds shared guidance. tests/AGENTS.md is scoped to tests because API testing rules are not needed for every task. The reusable workflow is stored in .agents/skills/implement-feature/SKILL.md; verify discovery and invocation with the chosen agent. The code was AI-assisted. A real plan, implementation session, review verdict and test run are still needed for the required reflection.
