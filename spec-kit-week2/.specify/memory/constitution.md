# Quote of the Day Constitution

## Core Principles

### Keep the page self-contained
Use plain HTML, CSS, and JavaScript with a built-in quote list. The page must
operate without a network request for quotes or storage.

### Preserve the reader's choice
Favorites are explicit choices. Preserve valid saved choices and recover
gracefully if local storage is corrupt or unavailable.

### Test observable behavior
Verify quote selection, favorite toggling, and restoration through the same
events and rendered state a reader uses.

### Keep controls accessible
Use native buttons, visible labels, and an announced favorite toggle state.

### Change the spec first
When review exposes ambiguity, update the requirements and verification before
changing the implementation.

## Scope

One page, one quote at a time, one collection of favorites for the current
browser. Accounts and server persistence are outside the assignment.

## Development Workflow

Review the spec and plan before completing tasks. Change behavior and
acceptance checks together, and verify convergence against both.

## Governance

Changes to these principles must be recorded in this file and reviewed with
the related feature artifacts.

**Version** 1.0.0 · **Ratified** 2026-12-06 · **Last amended** 2026-12-06
