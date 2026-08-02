# 8 Lenses — Detail

Load only when a lens in SKILL.md is unclear. A healthy codebase isn't
perfect; engineers keep checking whether yesterday's reasonable decision still
fits today's system. Revisit a decision when: assumptions fail, callers
diverge, ownership blurs, scale changes, failures get hard to investigate,
temporary paths outlive their purpose.

## 1. Ambiguity

- **What**: code gets hard before it breaks; vague names force readers to reconstruct boundaries.
- **Signals**: `processOrder`-style names covering validate/charge/update/ship/notify; one function mixing unrelated decisions; bool params encoding meaning; generic `utils` modules.
- **Moves**: rename verb+object; separate decisions into ops with real responsibility + failure boundary; explicit states over bools; give helpers an owner.
- **Don't**: split for its own sake. Naming alone won't fix consistency — cross-boundary workflows still need idempotency/reconciliation (lenses 2/4).

## 2. Assumptions → executable evidence

- **What**: assumptions (unique emails, UTC, no double-capture) are dangerous when invisible. Move knowledge from heads into verifiable mechanisms.
- **Signals**: read-then-check uniqueness (race: both pass, both insert); invariant enforced in 1 layer; policy stated in comments/PR, not code; inconsistent normalization (email case).
- **Moves**: DB constraint/unique index as final guard (app check stays for a friendly error); types making invalid states unrepresentable; boundary validation; tests/observability proving the assumption holds.
- **Ask**: if this assumption turns false, where can the system detect it most reliably?
- **Don't**: enforce unbreakable assumptions. Every durable invariant needs ≥1 reliable check.

## 3. Ownership

- **What**: decisions without owners → "who did this?" unanswerable when state corrupts.
- **Signals**: unrestricted `update(rec,{status})` from checkout/webhook/admin/worker/refund/reconcile; no legal-transition check; no single place translating external events into internal decisions.
- **Moves**: expose a named op `markCaptured(paymentId, ref, at)` centralizing legality, prior states, evidence, follow-up work; route changes through the boundary.
- **Don't**: centralization costs — justify only when multiple callers must make the same decision consistently; an oversized transition framework is its own smell.

## 4. State space

- **What**: complexity hides in combinations; bool flags represent realities the business calls impossible.
- **Signals**: flag combos impossible (`active`+`paused`+`cancelled`); repeated defensive checks across callers; lifecycle w/o enforced transitions.
- **Moves**: explicit state carrying its own fields; transition map; route all changes through enforcement (the map alone protects nothing).
- **Don't**: ceremony for a trivial 2-state feature. Act when you see repeated defensive logic.

## 5. Failure evidence

- **What**: healthy ≠ never fails; it explains failures well enough to investigate.
- **Signals**: `throw "something went wrong"`; `log(error)` w/o context; conflated types that change the response (declined ≠ timeout; timeout post-side-effect needs reconcile; already-captured returns result, not retry).
- **Moves**: structured ctx: entity ids, attempt, retry count, correlationId, serialized error; centralize the serializer; preserve reject/retry/reconcile/idempotent/alert distinctions.
- **Ask**: what will the investigator need when the original context is gone?
- **Don't**: log volume — costs, leaks, buries evidence.

## 6. Abstractions

- **What**: abstractions start good, callers diverge; "reusable" code needs every caller's exception to understand.
- **Signals**: growing option params; branches per caller; flags forcing behavior.
- **Moves**: remove params; split; return caller-specific logic; duplicate small unstable code; delete a framework more complex than its implementations.
- **Criterion**: behavior changes for same reasons? not similar-looking code. Independently-evolving duplicate lines can beat one coordinating abstraction.
- **Don't**: split when callers still share behavior.

## 7. Temporary code

- **What**: flags/compat/migrations become infrastructure when nobody records the removal condition.
- **Signals**: flag w/o exit; compat nobody remembers; migration in the hot path; new/legacy paths w/o note on current rules.
- **Moves**: every temp path needs exit condition + owner: removal event? cleanup owner? proof metric old path unused? deletion risk?
- **Don't**: migrations can take months; clients may linger. Difference = ownership. Branch w/o removal plan = undocumented permanent complexity.

## 8. Next change

- **What**: a correct feature can make the next change hard (rule buried in controller soup).
- **Signals**: business rule in transport/persistence layers; likely change spans unrelated layers.
- **Moves**: extract an owned boundary (`discountPolicy.calculate(...)`) when rules/tests/change are independent.
- **Test**: can the change be located quickly, made locally, tested w/o disturbing unrelated behavior?
- **Don't**: extract trivial local never-changing expressions; don't predict all futures — keep likely ones local.

## Checklist (one pass)

- [ ] Ambiguity: name/shape says which decision + who owns it?
- [ ] Assumptions: any false→silent-break assumption w/o enforcement/test/observability?
- [ ] Ownership: state writable by many, no legal-check point?
- [ ] States: flag combos / defensive re-checks beyond the domain?
- [ ] Failure: error/log loses the investigator's context?
- [ ] Abstraction: callers diverged, forcing flags/branches?
- [ ] Temporary: flag/branch/migration w/o exit condition + owner?
- [ ] Next change: likely change spans unrelated layers?

*Source: "What Senior Engineers Keep Doing in Healthy Codebases" (codetune,
Medium — https://medium.com/@codetune/what-senior-engineers-keep-doing-in-healthy-codebases-5d779feef51c).*
