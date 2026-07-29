# Agent Workflow Constitution

This repository uses a strict request workflow for frontend delivery in Codex/Codex App.

## Default Entrypoint

- Use `frontend-agent-framework` as the single default entry skill.
- New requirement: let the main skill decompose the request into the full lifecycle and start from `intake`.
- Direct-change request: start from `intake`, use the request as the delivery unit, and skip PRD-only requirement analysis and splitting.
- Bug or defect request: start from `bugfix-intake`, normalize the defect into the standard request workspace, and then enter the request-level downstream lifecycle.
- Existing request: resume from `docs/requests/<request-id>/state.json`, let the main skill recover the current stage, and continue orchestrating from there.

## Non-Negotiable Gates

- Never start coding before a request workspace exists under `docs/requests/<request-id>/`.
- Never let a PRD-driven request enter `requirement-splitting` before a durable `requirement-analysis` artifact exists.
- Never let a PRD-driven request enter `page-design`, `spec`, `architecture-design`, or `plan` before durable requirement-splitting artifacts exist.
- Page-oriented work requires `page-design` before `spec` when layout, styling, or interaction structure is material.
- Architecture-sensitive work requires a framework-approved `spec`, then `architecture-design`, before `plan`.
- Never implement before the active delivery unit has framework-approved `spec/spec.md` and `plan/plan.md` artifacts. These approvals are framework gates, not user approval prompts.
- Never declare work complete before `verification/verification.md` and `review/review.md` both exist, all applicable verdicts pass, the self-healing assessment has no unresolved blockers, `state.json.stage=complete`, and `state.json.loop.state=complete`.
- When requirements change, update request artifacts first and roll back to the owning stage: `requirement-analysis`, `requirement-splitting`, `spec`, `architecture-design`, or `plan` as applicable.
- Treat `state.json` as the source of truth for the current stage, active delivery unit, approvals, module flow, and loop state.
- Treat approved requirement scope as closed. New user-visible or business-semantic content requires an original requirement reference or explicit human confirmation; repository code, tests, neighboring modules, conventions, and quality policies may constrain implementation but cannot create product scope.
- Never justify implementation after the fact by adding unsupported content to spec or plan artifacts. Remove the unapproved content or roll back to the owning upstream stage first.

## Skill Architecture

- The main skill owns lifecycle decomposition, loop control, progression control, gate checks, and stage routing.
- The main skill also owns the goal contract and decides whether workflow-style parallel scale is justified.
- Stage subskills own stage-local execution rules only.
- Policy and template material lives under `frontend-agent-framework/references/` and is loaded on demand.
- Legacy top-level `workflow-*`, `policy-*`, and `templates-*` skills are removed and should not be reintroduced.

## Request Lifecycle

The canonical PRD-driven lifecycle is:

`intake -> requirement-analysis -> requirement-splitting -> page-design? -> spec -> architecture-design? -> plan -> execute -> verify -> review -> complete`

The direct-change request-level lifecycle is:

`intake -> page-design? -> spec -> architecture-design? -> plan -> execute -> verify -> review -> complete`

The bugfix request-level lifecycle is:

`bugfix-intake -> page-design? -> spec -> architecture-design? -> plan -> execute -> verify -> review -> complete`

Use `page-design` when layout, styling, or interaction structure materially shapes the request. Use `architecture-design` when module or file ownership, code relationships, dependency direction, function or type design, state/data topology, shared abstractions, side-effect orchestration, or repeated production business semantics materially shape delivery.

For split PRD-driven work, deliver modules sequentially. One module must complete its entire downstream lifecycle and pass `review` before the next module starts.

The main skill advances this lifecycle through a control loop:

`observe state -> decide next action -> dispatch one stage or gate recovery action -> observe result -> iterate`

Verification or review findings must return to the owning stage and continue in the same workflow run. Implementation defects return to `execute`, plan gaps to `plan`, architecture gaps to `architecture-design`, and requirement or specification gaps to the appropriate upstream stage. Mark the loop blocked only when internal recovery has been exhausted and a real external or human-confirmation gate remains.

Within this repository:

- goal decides what counts as done
- loop decides how the orchestrator keeps re-evaluating
- workflow decides whether execution should stay serial or fan out in parallel

## Form Data Adaptation Constraints

- When an API response and a frontend form control use different value semantics, normalize the value in the data adaptation layer, such as `fromDetail`, a mapper, or an adapter. Do not apply display-oriented fallback fixes in component `computed`, `watch`, or template branches.
- Normalize the unselected semantics required by `Select`, `Cascader`, `CheckboxGroup`, and similar controls before detail data enters the form model. Examples include converting an empty string to `undefined` and converting invalid array values to an empty array.
- Treat these cases as data-semantic adaptation and fix them in the adaptation layer. Only pure presentation concerns, such as time text, status text, and color mapping, belong in the view layer.
