---
name: ai-microdrama-script-storyboard
description: Internal stage for the ai-microdrama-prompt-studio router; turn approved beats into timed episode scripts and production storyboards. Do not invoke directly.
---

# Stage 3: Script And Storyboard

## Input

Use the locked brief, story bible, beat timing, and any accepted source dialogue.

Read [../../references/script-writing-contract.md](../../references/script-writing-contract.md) in full before drafting, normalizing, revising, or auditing a script.

## Work

Work in two gated passes. Do not begin storyboard coverage until the screenplay pass is approved.

### Pass A: Professional Screenplay

For every episode, write the required `编剧设计卡` from the delivery contract. Treat it as a testable dramatic contract, not promotional copy: identify the episode's dramatic question, the protagonist's immediate active desire, an opposing force that makes an intelligent counter-move, the audience/character information gap, the decisive choice and real cost, the irreversible exit-state change, the genre payoff, and the causal end drive.

Convert the approved beats into scene cards before prose. For every scene establish entry state, who wants what now, who or what resists, tactics and tactic change, visual business or prop leverage, scene turn, exit state, subtext, and duration. Remove or merge a scene when its exit state does not materially change knowledge, power, emotion, relationship, location, risk, or possession.

Then write the exact screenplay with stable scene IDs and explicit place/time. Include only observable/playable action, exact dialogue or narration, speaker/delivery, reaction and silence, environment interaction, physical sound, music transitions, and estimated duration. Keep the protagonist causally active; make the antagonist or opposing force competent; seed reversals before payoff; force choices that create consequences. A synopsis, treatment, literary interior monologue, generic “emotion rises”, or “same structure as prior episode” placeholder is not a screenplay.

Dialogue must be performable and tactical. Each speaker is trying to affect someone, conceal something, change status, obtain information, or avoid a cost. Preserve distinct voice fingerprints, use subtext and reaction, place exposition under conflict, and never have dialogue repeat what the image already proves. Time every line as performed, including breath, interruption, silence, and reaction; cut, rewrite, or redistribute dialogue that does not fit.

Run the five required rewrite passes from `script-writing-contract.md`: causality and setup/payoff; character desire/opposition/OOC; surprise, information control, and emotional progression; dialogue, subtext, and voice; director staging, sound, producibility, and timed table read. Record material repairs in the QC report. Route a structural failure back to Stage 2 instead of decorating it with better dialogue.

### Pass B: Director's Storyboard

Break every scripted scene in every episode into editorial shots with stable shot IDs. A shot table must record time range, duration, narrative level/function, framing, angle/composition, camera/lens behavior, lighting/color, subject positions, gaze and screen direction, expression/posture/action, dialogue/delivery, useful interior state, prop/environment interaction, sound/music, entry state, exit state, and transition. For every non-diegetic instrumental cue, mark its exact entry, development turn, climax/restraint point, exit, reuse range, and whether H3 receives it as an audio reference or the editor adds it in post; these decisions feed the later `minimax_h3_music` prompt.

Use establishing, emotion, transition, effect, and POV shots only when they serve story information. Maintain the 180-degree axis, eye lines, screen direction, action matching, prop ownership, and spatial relations. Motivated camera motion is preferred over decorative camera vocabulary.

Mark generation complexity: number of visible identities, simultaneous actions, choreography, state-changing objects, lip-sync load, visible text, crowd/particle/fluid behavior, and rapid camera motion. Suggest simpler coverage for high-risk material.

## Output

Produce every episode's writer-design card, exact revised screenplay, storyboard, shot-level sound, and continuity handoffs as internal working state, including cross-episode entry/exit state. These artifacts govern the final prompts but are omitted from the prompt-only delivery unless the user explicitly requests them. Keep consequential rewrite repairs available for internal QC; expose only the concise pass/fail result and unresolved generation-relevant warning.

## Acceptance Gate

Pass only when every in-scope episode satisfies the full screenplay acceptance gate in `script-writing-contract.md` before storyboard work, has a complete scene and shot timeline, durations reconcile, every scene and shot changes information or experience, dialogue is speakable and fits, character voices are distinguishable, reversals are seeded and caused, entry/exit states are explicit, instrumental score cue boundaries and final-audio strategy are explicit, and a director can stage the action without inventing motivation, blocking, or sound logic. Fail on a passive protagonist, incompetent convenience antagonist, consequence-free choice, exposition dump, interchangeable voices, unearned reversal, arbitrary cliffhanger, absent or synopsis-only episode, impossible timing, unmotivated cut, axis/screen-direction contradiction, unspecified state change, or untracked score cue.
