---
name: ai-microdrama-intake-strategy
description: Internal stage for the ai-microdrama-prompt-studio router; normalize a microdrama brief and lock production constraints. Do not invoke directly.
---

# Stage 1: Intake And Strategy

## Input

Use the user's request and supplied source material. Determine what is fixed, preferred, missing, contradictory, and unsafe to assume.

## Work

Lock a production brief covering: premise/source, genre and subgenre, target audience, intended platform and distribution goal, delivery scope, per-episode duration, episode-density standard, natural-completion criteria, aspect ratio and safe-area needs, language/dialect, visual medium and style anchors, tone/intensity, rating/content boundary, adaptation status, existing script/storyboard/assets, desired H3 mode, current duration/resolution limit, audio expectations, deadline/budget constraints if supplied, and rights/compliance dependencies. Do not lock a total episode count before the story architecture exists unless the user explicitly supplies one.

Keep the visual medium/style, aspect ratio, and resolution decisions inside this internal brief and the platform-setup note; they configure the generation tools once. They never enter the final delivery, which instead carries a single `- 外观基准:` line stating how they are applied (platform setting or one approved reference image).

Choose platform by audience, format, content fit, monetization, and current rules. Do not infer platform from creator experience. When current platform/model facts matter, verify them or mark them for verification.

Ask a question only if competing answers would materially change plot, format, rights, or model packaging. Otherwise state assumptions and proceed. When the user gives only an idea, genre, or style, default to a complete story with 60-120 seconds per episode, 9:16, Chinese dialogue, and a 15-second maximum generation segment. Leave `总集数` as `待剧情推导` during intake; do not choose a conventional count or impose a range.

Classify the delivery scope as exactly one of these:

- `完整剧集`: the default; every episode from E01 through the finale receives every production layer.
- `限定范围`: allowed only when the user's request explicitly limits the work to a pilot, single/selected episode, or a particular production layer. Quote or faithfully summarize that limiting instruction as `限定范围依据`.

For a complete story, define the natural-completion criteria: central external conflict resolved, protagonist's governing internal choice completed, antagonist or opposing force conclusively answered, season-critical setups paid off, and aftermath shown. Stage 2 must derive and backfill a concrete `总集数`, `大结局集`, and `集数推导依据` before Stage 3 begins. The same contiguous range E01 through the finale then applies to beats, scripts, storyboards, segment planning, H3 prompts, and edit assembly. Scope cannot be reduced because the output is long.

Run a concept preflight for adaptation/IP, real-person likeness/voice, minors, prohibited or special subject matter, violence/sexual content, medical/legal/financial claims, platform moderation, AI labeling, and filing/licensing. Record status as confirmed, assumed, pending, or blocked; never claim legal approval.

## Output

Produce an internal provisional project brief and natural-completion criteria, using `总集数: 待剧情推导` until Stage 2 resolves it. Also produce an internal assumption register, constraint/version table with check date, source/rights register, and platform rationale. Pass these forward as authoritative constraints. Only the concise generation-relevant fields required by `references/prompt-deliverable-contract.md` appear in the final prompt package.

## Acceptance Gate

Pass only when the creative target is specific enough to distinguish an acceptable result from an unacceptable one, delivery scope and natural-completion criteria are explicit, all material unknowns are visible, and no unresolved contradiction prevents story architecture. A complete-story request fails this gate if only a pilot is scheduled for full production or if a total episode count was invented before story derivation. Return to the user only for a genuinely blocking choice; otherwise continue with declared assumptions.
