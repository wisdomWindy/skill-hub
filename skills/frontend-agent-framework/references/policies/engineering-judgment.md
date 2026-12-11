# Engineering Judgment Policy

## Scope

Use this policy for every delivery unit that diagnoses existing behavior, fixes a reported defect, changes how a failure or a state is surfaced to the user, or optimizes something that already works.

This policy owns the credibility of the diagnosis and of the fix itself: whether the cause is demonstrated, whether the fix can actually be reached by a user, whether it is the smallest mechanism that covers the class of defect, and whether the evidence is re-runnable. It does not own diff hygiene, test design, cleanup, or intent; those stay with `human-review-readiness.md`, `testing.md`, `clean-code.md`, and `user-intent.md`.

## Judgment Chain

Every fix, defect diagnosis, or behavior correction must run this chain and record it:

1. Observe first. Reproduce, probe, measure, or read the log line that proves the current behavior before changing anything.
2. Name the mechanism, not the symptom. "It shows two toasts" is a symptom; "the dialog component is mounted twice" is a mechanism.
3. Enumerate every cause in the chain. Real defects frequently have two or three stacked causes; fixing the first one leaves the report reproducible.
4. Prove the activation path. A correction that no real flow reaches is not a fix.
5. Choose the smallest mechanism that covers the class. Remove the duplicate producer instead of masking its output; serialize the racing writer instead of retrying.
6. Bound the side effects: idempotency, concurrency, cache invalidation, stored-state migration, and failure fallback must be part of the decision.
7. Pay the cost honestly. Latency, bandwidth, disk, and user waiting time are design inputs, not footnotes.
8. Lock the behavior with a test at the level where the defect lived: assertion on the mechanism when the mechanism is testable, contract assertion at the seam when it is not.
9. Keep the failure diagnosable: specific code, actionable message, and a log carrying the underlying cause.

## Good vs Bad

| Dimension | Good (pass) | Bad (fail) |
| --- | --- | --- |
| Cause | The mechanism is named and backed by evidence | The symptom is patched and the report stays reproducible |
| Evidence | Log line, measurement, probe, or reproduced failure quoted in the artifact | Inference, intuition, or "should work" |
| Activation | The entry point is proven reachable in the real flow | The correction lives in a path the user never triggers |
| Mechanism size | The smallest change that covers the class of defect | A per-instance guard, a retry, or a timer that hides the producer |
| Concurrency and idempotency | Repeated or concurrent triggers are serialized or deduplicated | Two identical heavy operations race over the same files or port |
| Cost awareness | Expensive checks are cached with an explicit invalidation rule | A multi-second probe runs on every user toggle |
| UI truthfulness | Displayed state derives from the real data; copy matches the actual stage | A static "downloading 6–7 GB" while merely checking; a status badge driven by the wrong signal |
| Redundancy | One control per decision, one owner per behavior | The same decision expressed by two panels, two buttons, or two toggles the user must reconcile |
| Error reporting | Specific code plus actionable guidance, with the underlying cause logged | A generic "local feature unavailable" that replaces the real reason |
| Stored state | Old values are migrated or normalized once, on read or save | A stale override silently keeps winning after the UI that set it is gone |
| Non-destructive edit | Read before write; recover from version control on a mistake | A blind overwrite of an existing file that deletes content |
| Diff hygiene | Scoped hunks; line endings matched to the repository | Whole-file rewrites that hide the real change |
| Optimization | Measured before and after, with an honest multiplier and a named bottleneck | Claiming linear speedup from process count without measurement |
| Cleanup | Tracked status verified before deleting; kept items justified | Deleting without checking what is version-controlled |

## Blockers

Treat these as blockers:

- A fix whose cause is asserted but not demonstrated, or whose artifact quotes no observation.
- A correction that cannot be reached from the flow the user reported, even if the code is correct in isolation.
- A symptom-masking mechanism where the duplicate producer, racing writer, or wrong signal is still present.
- Concurrent or repeated work that is not made idempotent while the policy's scope applies.
- A user-visible state or copy that disagrees with the real data or the real stage.
- Two controls or panels expressing the same decision, or an affordance retained only because removing it was not considered.
- A generic error code that hides an available, actionable cause.
- A stored value that was correct under a removed UI and is now applied silently.
- A destructive edit performed without reading the target first, or without a recovery path.
- An optimization claim that was not measured, or that optimizes a cost that is not the bottleneck.
- A regression that is not locked by a test at the level where it lived, with no recorded reason.
- Deleting or rewriting files without checking version-control status first.

## Judgment Record

For an in-scope delivery unit, the verification and review artifacts must let a reviewer answer:

- What was observed, and where is that observation recorded?
- What is the mechanism, and which causes were found and fixed?
- Why does the real user flow reach this fix?
- Which alternatives were rejected, and why is this the smallest mechanism that covers the class?
- What does the fix cost, and was anything measured before and after?
- Which test locks the behavior, and why at that level?
- What residual risk remains?

## Calibration Cases

These are compressed, repo-agnostic recordings of real judgments. They calibrate the bar; they are not templates to copy.

- Duplicate success toasts after a preparation finished. First fix deduplicated per component instance and still showed two messages; the actual mechanism was the dialog mounted twice, once by the shell and once by the page. Removing the duplicate mount was the fix; the per-instance timer was the symptom mask.
- "GPU not detected" on a machine with a GPU. Three stacked causes: the dependency mirror installed a CPU-only build, the repair path was only reachable when the environment was *not* ready, and a running service kept its old interpreter. Fixing one of them changed nothing observable.
- A failed test reported "local feature unavailable". The engine chain ended on a placeholder engine whose generic error replaced the more specific engine error. Keeping the informative error, not rewording the generic one, made the failure diagnosable.
- A preparation panel claimed a multi-gigabyte download on every toggle while the package manager log said `Using cached`. The cost was real but wrong: a 33-second module import per toggle; the version file answered the same question in 21 milliseconds.
- Multi-process downloading was requested for a 2 GB artifact. Measurement showed 3.6 MB/s single-stream and 6.1 MB/s with four connections; the larger waste was the same artifact downloaded twice by two concurrent preparations. Serialization was the bigger win; the multiplier was reported honestly instead of as linear.
- A removed control kept winning. The picker that wrote a stored voice override was deleted, but the value it had written still applied; the fix was a one-time migration on load, not a new picker or a hidden default.
- A release tag was pushed while `main` had moved on. Merging the remote commit preserved the tagged commit; rebasing would have rewritten the commit the tag pointed at while the artifact was already published.
- A cleanup deleted build caches only after confirming the working tree was clean and the paths were ignored, and reported what was intentionally kept.
