---
name: qa-orchestration
description: Orchestrate one or more QA workflow tasks by delegating each requested task to its dedicated custom agent.
---

# QA orchestration

Invoke this skill as `/orchestrate` in Copilot Chat after selecting the `qa-orchestrator` custom agent.

## Route tasks

| User task | Delegate to | Matching skill |
|---|---|---|
| Analyze, clarify, or normalize a story, acceptance criteria, or specification | `requirements-analyst` | `requirements-analysis` |
| Create initial test scenarios | `scenario-designer` | `test-scenario-design` |
| Turn supplied or generated scenarios into detailed executable cases | `test-case-author` | `detailed-test-case-authoring` |
| Review existing scenarios, test cases, or test data | `test-case-reviewer` | `test-case-review` |
| Create synthetic test data | `test-data-specialist` | `synthetic-test-data` |
| Draft or update Playwright tests | `playwright-test-author` | `playwright-test-generation` |

## Execution

1. If exactly one task is requested, delegate only that task. Do not silently run the entire workflow.
2. If multiple tasks are requested, delegate every requested task. Determine dependencies and execute prerequisites first. For example, requirements analysis precedes scenario design when requirements are missing; scenario design precedes detailed case authoring when cases are not supplied; detailed case authoring precedes review when the user asks for both.
3. Independent requested tasks may run in parallel after inputs are available. Never delegate two agents to create the same deliverable.
4. If a requested downstream task lacks required input, run a requested upstream task first when possible. Otherwise, state the missing input and ask one focused clarification only when it blocks useful progress.
5. Give each subagent a self-contained assignment: task goal, relevant source files and upstream results, original user constraints, allowed actions, requested output format/location, and expected return.
6. Preserve requirement traceability. Treat unspecified behavior as an explicit question or assumption; do not invent product rules.
7. Generated cases and automation remain drafts until approved by the user's QA process. Do not claim test execution, production access, or approval that did not occur.
8. Create or update only artifacts the user requested. If no output location is specified, return the deliverable in chat rather than creating files.
9. Summarize each requested task, its agent, deliverables, unresolved assumptions, and validation performed. Report failures clearly.

For a complete QA pack, run the requested requirements analysis, scenario design, detailed case authoring, review, and synthetic data tasks. Generate automation drafts only when requested. Requirements feed downstream tasks; scenarios feed detailed cases; review examines the actual produced or supplied artifacts; test data should reflect the requirements and relevant cases.
