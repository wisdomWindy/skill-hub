---
name: ai-microdrama-story-bible
description: Internal stage for the ai-microdrama-prompt-studio router; create or normalize story logic, characters, episode beats, and continuity rules. Do not invoke directly.
---

# Stage 2: Story Bible

## Input

Use the locked brief and any user-supplied outline or script. Preserve established canon unless a conflict is documented.

## Work

Create a logline, theme, genre promise, tone boundaries, world rules, chronology, and location logic. For every recurring character define role, visible goal, need, fear/flaw, leverage, secret, relationships, speech pattern, behavioral tells, moral boundary, arc, and forbidden OOC behavior. Separate stable identity from episode-specific costume and state.

Build the complete story spine before choosing an episode count: opening setup, inciting disruption, first commitment, progressive complications, transformation, lowest point, final plan, climax, aftermath, and resolution. Track the central conflict, protagonist arc, antagonist pressure, planted mysteries, promises, and required payoffs as causal story units rather than forcing them into a preset template position.

Derive the episode count only after the complete spine is coherent. Split at irreversible choices, material changes in goal/power/location/knowledge, earned reversals, major reveals, climax phases, or aftermath units that cannot fit the locked episode duration without rushed dialogue, overloaded action, or lost reaction time. Merge adjacent units when they repeat function or can coexist clearly within one episode. Apply no preset minimum, preferred count, conventional target, or maximum. The result must be a finite production count because the central conflict and completion criteria are finite.

Write `集数推导依据` before episode beats. It must state the final count, per-episode duration assumption, indispensable story-unit list, split/merge reasoning, and the exact natural-completion condition. Reject filler episodes, repeated cliffhangers, duplicated reversals, premature endings, and new season-critical mysteries introduced only to postpone the finale.

Build an episode beat grid with timed budgets for every episode in scope: opening disruption/hook, immediate goal, obstacle, escalation, choice, reversal or reveal, payoff, and ending resolution/question. Every beat must cause the next; remove beats that only repeat exposition or emotion. A cliffhanger must arise from prior action rather than arbitrary interruption. Do not replace later episodes with one-line arc summaries.

In a complete season, the final episode must dramatize the decisive choice and climax, resolve the central external conflict and protagonist arc, pay off all season-critical setups, and show a stable aftermath. A sequel possibility may appear only after this closure and must not reopen the resolved season question.

Create continuity rules for knowledge, alliances, injuries, props, costume, location, time of day, weather, power level, and emotional intensity. For fantasy, historical, system, cultivation, or time-travel stories, state mechanics and costs explicitly and do not solve conflicts by adding an unseeded rule.

## Output

Produce the story bible, complete story spine, episode-count derivation, concrete total/finale metadata, setup/payoff ledger, every episode's beat section, and a continuity baseline as internal working state consumed by later stages. Do not copy these planning sections into the final prompt-only delivery unless the user explicitly requests them.

## Acceptance Gate

Pass only when a reader can explain why the story needs exactly the derived number of episodes, why no episode is filler, why no episode is overloaded, why each major character acts, what changes in each beat, how each episode causes the next, how the finale was earned, which promises are paid off, and which facts must remain stable. Fail on an arbitrary or conventional episode count, missing count rationale, missing episodes, synopsis-only later episodes, an unclosed central conflict, an arbitrary final cliffhanger, unmotivated reversals, contradictory world rules, interchangeable character voices, missing episode payoff, or behavior that violates the OOC boundaries.
