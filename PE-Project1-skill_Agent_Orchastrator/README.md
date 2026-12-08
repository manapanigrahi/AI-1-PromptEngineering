# QA Skills, Agents, and Orchestrator

This project turns the QA workflow from `PE-Project1` into reusable GitHub Copilot custom agents and Agent Skills. Its `/orchestrate` command dispatches each requested task to its own specialist agent and skill.

## Execution flow

```mermaid
flowchart TD
    U[User describes one or more QA tasks] --> O[Select qa-orchestrator and run /orchestrate]
    O --> R{Which tasks did the user request?}

    R -->|Requirements analysis| A[requirements-analyst<br/>requirements-analysis skill]
    R -->|Test scenarios| B[scenario-designer<br/>test-scenario-design skill]
    R -->|Detailed test cases| C[test-case-author<br/>detailed-test-case-authoring skill]
    R -->|Review| D[test-case-reviewer<br/>test-case-review skill]
    R -->|Synthetic test data| E[test-data-specialist<br/>synthetic-test-data skill]
    R -->|Playwright tests| F[playwright-test-author<br/>playwright-test-generation skill]

    A -. requirements .-> B
    B -. scenarios .-> C
    C -. cases to inspect .-> D
    A -. requirements and constraints .-> E
    C -. approved case details .-> F
    E -. test data .-> F

    A --> Z[Return requested deliverables, assumptions, and validation]
    B --> Z
    C --> Z
    D --> Z
    E --> Z
    F --> Z
```

The diagram shows possible handoffs, not a mandatory pipeline. The orchestrator runs only the task or tasks requested:

- **One task:** delegate just that task. For example, asking only for test-data review does not trigger scenario generation.
- **Several tasks:** delegate all requested tasks, supplying outputs from prerequisites to downstream agents. Independent tasks may run in parallel.
- **Missing inputs:** use a requested upstream task to create them when possible; otherwise explain what is missing or ask a focused clarification.
- **No output path given:** return the result in chat instead of creating files. Generated cases and automation remain drafts until approved.

### Request execution lifecycle

```mermaid
flowchart TD
    S([Start]) --> U[Read the user's /orchestrate request and supplied context]
    U --> C{Are required inputs available?}
    C -->|No, but an upstream task was requested| P[Run the requested prerequisite task]
    P --> C
    C -->|No, and no prerequisite can supply them| Q[Explain the missing input or ask a focused question]
    Q --> E([End])
    C -->|Yes| T{How many tasks were requested?}
    T -->|One| O[Select that task's specialist agent and skill]
    T -->|Multiple| D[Build a dependency order for requested tasks]
    D --> I{Can any requested tasks run independently?}
    I -->|Yes| X[Run independent specialist tasks in parallel]
    I -->|No| O
    X --> M[Pass prerequisite outputs to dependent tasks]
    M --> O
    O --> W[Collect the requested task deliverables]
    W --> R[Report results, assumptions, open questions, and validation]
    R --> E
```

## How to use the framework

1. Open this folder as the VS Code workspace so Copilot discovers `.github/agents/` and `.github/skills/`.
2. In Copilot Chat, select the `qa-orchestrator` custom agent.
3. Enter `/orchestrate` and describe the exact task or tasks. Attach or identify the relevant requirements, scenarios, cases, review criteria, and project files.
4. State any output format and destination. For automation tasks, identify the existing non-production test project and the case IDs to automate.
5. Review the returned deliverables, assumptions, and validation notes. Resolve open product questions and obtain QA approval before treating generated artifacts as final.

Example requests:

```text
/orchestrate Analyze examples/password-reset/requirements.md and return traceable requirement IDs.

/orchestrate Generate test scenarios from examples/password-reset/requirements.md. Include requirement mapping and assumptions.

/orchestrate Review my supplied password-reset cases against examples/password-reset/requirements.md and examples/password-reset/review-criteria.md.

/orchestrate Create synthetic data and draft a Playwright test for approved case PR-004. Use the existing non-production test framework.

/orchestrate Build a QA pack from the password-reset example: analyze requirements, generate scenarios, expand them into detailed cases, review the cases, and create synthetic test data.
```

For one-off work, a specialist agent can also be selected directly in Copilot Chat. Use `/orchestrate` when you want the dispatcher to choose and coordinate one or more specialists.

## Agent and skill map

Each task agent has a matching skill that defines its workflow and output expectations. `qa-orchestrator` is the dispatcher and uses the `qa-orchestration` skill; it does not replace the specialists.

| Task | Agent file | Skill file | Purpose |
|---|---|---|---|
| Dispatch one or more requested tasks | `.github/agents/qa-orchestrator.agent.md` | `.github/skills/qa-orchestration/SKILL.md` | Routes requested work, handles dependencies, and summarizes results. Invoke the skill as `/orchestrate`. |
| Analyze requirements | `.github/agents/requirements-analyst.agent.md` | `.github/skills/requirements-analysis/SKILL.md` | Extracts testable requirements, traceability IDs, constraints, assumptions, and open questions. |
| Design test scenarios | `.github/agents/scenario-designer.agent.md` | `.github/skills/test-scenario-design/SKILL.md` | Produces prioritized, requirement-mapped scenarios across relevant coverage areas. |
| Author detailed cases | `.github/agents/test-case-author.agent.md` | `.github/skills/detailed-test-case-authoring/SKILL.md` | Expands scenarios into actionable preconditions, data, steps, and expected results. |
| Review QA artifacts | `.github/agents/test-case-reviewer.agent.md` | `.github/skills/test-case-review/SKILL.md` | Checks coverage, traceability, invented behavior, privacy, and automation feasibility. |
| Generate synthetic data | `.github/agents/test-data-specialist.agent.md` | `.github/skills/synthetic-test-data/SKILL.md` | Creates deterministic fictional test records with category coverage and masking. |
| Draft Playwright tests | `.github/agents/playwright-test-author.agent.md` | `.github/skills/playwright-test-generation/SKILL.md` | Creates focused tests that follow an existing Playwright project's conventions. |

## Example files

| File | Purpose |
|---|---|
| `examples/password-reset/requirements.md` | Sample password-reset story, acceptance criteria, policy, interfaces, and explicitly unspecified behavior. Use it to try requirement analysis or scenario design. |
| `examples/password-reset/review-criteria.md` | Feature-specific checklist for reviewing coverage, traceability, synthetic data, priorities, and automation suitability. |

## Framework conventions

- Requirements and supplied project artifacts are the source of truth; do not invent business rules, fields, status codes, messages, or boundary conventions.
- Keep assumptions and unresolved product decisions separate from verified requirements.
- Preserve requirement traceability from analysis through scenarios, cases, and review.
- Use fictional test data only. Playwright work must use a non-production environment, established project patterns, and environment-provided credentials.
- Do not claim tests ran, production was accessed, or QA approval was granted unless that actually happened.

The original generated workbooks, test framework, and environment files are not copied here. Provide the appropriate non-production project context when requesting work that depends on them.
