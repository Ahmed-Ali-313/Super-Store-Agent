---
id: 1
title: Update project constitution for Conversational UI
stage: constitution
date: 2025-12-07
surface: agent
model: gemini-1.5-flash-latest
feature: none
branch: main
user: user
command: /sp.constitution
labels: ["constitution", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - null
---

## Prompt

description: Create or update the project constitution from interactive or provided principle inputs, ensuring all dependent templates stay in sync
---

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

You are updating the project constitution at `.specify/memory/constitution.md`. This file is a TEMPLATE containing placeholder tokens in square brackets (e.g. `[PROJECT_NAME]`, `[PRINCIPLE_1_NAME]`). Your job is to (a) collect/derive concrete values, (b) fill the template precisely, and (c) propagate any amendments across dependent artifacts.

Follow this execution flow:

1. Load the existing constitution template at `.specify/memory/constitution.md`.
   - Identify every placeholder token of the form `[ALL_CAPS_IDENTIFIER]`.
   **IMPORTANT**: The user might require less or more principles than the ones used in the template. If a number is specified, respect that - follow the general template. You will update the doc accordingly.

2. Collect/derive values for placeholders:
   - If user input (conversation) supplies a value, use it.
   - Otherwise infer from existing repo context (README, docs, prior constitution versions if embedded).
   - For governance dates: `RATIFICATION_DATE` is the original adoption date (if unknown ask or mark TODO), `LAST_AMENDED_DATE` is today if changes are made, otherwise keep previous.
   - `CONSTITUTION_VERSION` must increment according to semantic versioning rules:
     - MAJOR: Backward incompatible governance/principle removals or redefinitions.
     - MINOR: New principle/section added or materially expanded guidance.
     - PATCH: Clarifications, wording, typo fixes, non-semantic refinements.
   - If version bump type ambiguous, propose reasoning before finalizing.

3. Draft the updated constitution content:
   - Replace every placeholder with concrete text (no bracketed tokens left except intentionally retained template slots that the project has chosen not to define yet—explicitly justify any left).
   - Preserve heading hierarchy and comments can be removed once replaced unless they still add clarifying guidance.
   - Ensure each Principle section: succinct name line, paragraph (or bullet list) capturing non‑negotiable rules, explicit rationale if not obvious.
   - Ensure Governance section lists amendment procedure, versioning policy, and compliance review expectations.

4. Consistency propagation checklist (convert prior checklist into active validations):
   - Read `.specify/templates/plan-template.md` and ensure any "Constitution Check" or rules align with updated principles.
   - Read `.specify/templates/spec-template.md` for scope/requirements alignment—update if constitution adds/removes mandatory sections or constraints.
   - Read `.specify/templates/tasks-template.md` and ensure task categorization reflects new or removed principle-driven task types (e.g., observability, versioning, testing discipline).
   - Read each command file in `.specify/templates/commands/*.md` (including this one) to verify no outdated references (agent-specific names like CLAUDE only) remain when generic guidance is required.
   - Read any runtime guidance docs (e.g., `README.md`, `docs/quickstart.md`, or agent-specific guidance files if present). Update references to principles changed.

5. Produce a Sync Impact Report (prepend as an HTML comment at top of the constitution file after update):
   - Version change: old → new
   - List of modified principles (old title → new title if renamed)
   - Added sections
   - Removed sections
   - Templates requiring updates (✅ updated / ⚠ pending) with file paths
   - Follow-up TODOs if any placeholders intentionally deferred.

6. Validation before final output:
   - No remaining unexplained bracket tokens.
   - Version line matches report.
   - Dates ISO format YYYY-MM-DD.
   - Principles are declarative, testable, and free of vague language ("should" → replace with MUST/SHOULD rationale where appropriate).

7. Write the completed constitution back to `.specify/memory/constitution.md` (overwrite).

8. Output a final summary to the user with:
   - New version and bump rationale.
   - Any files flagged for manual follow-up.
   - Suggested commit message (e.g., `docs: amend constitution to vX.Y.Z (principle additions + governance update)`).

Formatting & Style Requirements:

- Use Markdown headings exactly as in the template (do not demote/promote levels).
- Wrap long rationale lines to keep readability (<100 chars ideally) but do not hard enforce with awkward breaks.
- Keep a single blank line between sections.
- Avoid trailing whitespace.

If the user supplies partial updates (e.g., only one principle revision), still perform validation and version decision steps.

If critical info missing (e.g., ratification date truly unknown), insert `TODO(<FIELD_NAME>): explanation` and include in the Sync Impact Report under deferred items.

Do not create a new template; always operate on the existing `.specify/memory/constitution.md` file.

---

As the main request completes, you MUST create and complete a PHR (Prompt History Record) using agent‑native tools when possible.

1) Determine Stage
   - Stage: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate Title and Determine Routing:
   - Generate Title: 3–7 words (slug for filename)
   - Route is automatically determined by stage:
     - `constitution` → `history/prompts/constitution/`
     - Feature stages → `history/prompts/<feature-name>/` (spec, plan, tasks, red, green, refactor, explainer, misc)
     - `general` → `history/prompts/general/`

3) Create and Fill PHR (Shell first; fallback agent‑native)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Open the file and fill remaining placeholders (YAML + body), embedding full PROMPT_TEXT (verbatim) and concise RESPONSE_TEXT.
   - If the script fails:
     - Read `.specify/templates/phr-template.prompt.md` (or `templates/…`)
     - Allocate an ID; compute the output path based on stage from step 2; write the file
     - Fill placeholders and embed full PROMPT_TEXT and concise RESPONSE_TEXT

4) Validate + report
   - No unresolved placeholders; path under `history/prompts/` and matches stage; stage/title/date coherent; print ID + path + stage + title.
   - On failure: warn, don't block. Skip only for `/sp.phr`.


/sp.constitution 

Project: Superstore Agent System Conversational UI (Customer & Admin Roles)

Core Principles:

Role Distinction: Maintain clear, visually distinct interfaces for the Customer Agent (Read-Only) and the Admin Agent (CRUD).

Immersive Aesthetic: Adhere strictly to the Cyberpunk Design System (Dark Mode, Neon, Glow Effects).

Security by Design: Authentication barriers must be visible and functionally integrated into the Admin Agent UI.

Conversational Flow: The chat interface must clearly manage and display conversation context.

Key Standards (The "Testable" Rules):

Color Palette: Must utilize a 90%+ dark background, with the Admin Agent favoring Cyber Blue/Green neon for primary actions and the Customer Agent favoring Electric Magenta/Purple.

Glow Implementation: All primary interactive elements (buttons, form submit) must utilize a CSS box-shadow or text-shadow glow effect on both :hover and :focus.

Admin Access: The Admin Dashboard must be rendered conditionally and only after successful token-based API authentication.

Data Latency: Initial load of inventory data via API must complete within 2 seconds (excluding network latency).

Chat Consistency: Conversation bubbles must be styled with a translucent or glassmorphism background to enhance the futuristic aesthetic.

Constraints:

API Reliance: The frontend must be entirely dependent on the existing FastAPI backend (src/api/main.py) for all data and logic.

Technology Stack: Strictly use React for components and CSS-in-JS/Tailwind for styling.

No Direct Database Access: All data modification must pass through the Admin Agent's REST API endpoint.

Success Criteria:

Role Separation: A non-authenticated user cannot visually or functionally access Admin CRUD forms.

Aesthetic Adherence: Passes a visual audit for consistent neon/cyberpunk theming across all components.

Functionality: Successful completion of one Create, Read, Update, and Delete cycle using the Admin UI forms.

## Response snapshot

The project constitution has been updated to version 1.0.0, establishing new principles, standards, and constraints for the Conversational UI of the Superstore Agent System.

**New Constitution Version:** 1.0.0
**Version Bump Rationale:** This is an initial, comprehensive constitution for the UI, significantly restructuring and adding new principles compared to the generic template.
**Files Flagged for Manual Follow-up:**
- .specify/templates/plan-template.md (pending)
- .specify/templates/spec-template.md (pending)
- .specify/templates/tasks-template.md (pending)
- .specify/templates/commands/sp.adr.toml (pending)
- .specify/templates/commands/sp.analyze.toml (pending)
- .specify/templates/commands/sp.checklist.toml (pending)
- .specify/templates/commands/sp.clarify.toml (pending)
- .specify/templates/commands/sp.constitution.toml (pending)
- .specify/templates/commands/sp.git.commit_pr.toml (pending)
- .specify/templates/commands/sp.implement.toml (pending)
- .specify/templates/commands/sp.phr.toml (pending)
- .specify/templates/commands/sp.plan.toml (pending)
- .specify/templates/commands/sp.specify.toml (pending)
- .specify/templates/commands/sp.tasks.toml (pending)
- README.md (pending)

**Suggested Commit Message:** docs: establish constitution v1.0.0 for Conversational UI

## Outcome

- ✅ Impact: Project constitution updated with new UI-specific principles, standards, and constraints.
- 🧪 Tests: null
- 📁 Files: The constitution file `.specify/memory/constitution.md` was updated.
- 🔁 Next prompts: The user might want to update the flagged templates or ask for other tasks.
- 🧠 Reflection: The process involved parsing a complex multi-part user prompt, mapping it to a template, performing versioning logic, and managing file operations, including creating a directory and writing two files.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): None
- Prompt variant (if applicable): None
- Next experiment (smallest change to try): None
