---
name: codebase-health
description: Read-only maintainability review of a codebase, module, or diff using eight senior-engineer habits — ambiguity, assumptions, ownership, state space, failure evidence, abstractions, temporary code, next-change fit. Never edits files; reports findings only. Use when the user asks to audit codebase or module health, review a PR or diff for design smells, or simplify/clarify code.
---

# Codebase Health — READ-ONLY

## Rule (top priority)

Skill NEVER edits/refactors files. Only `Read` / `Grep` / `Glob` + report.
User decides and applies fixes.

**Read scope: code only.** Default-skip non-code files unless directly
relevant to the code under review: virtualenvs (`.venv`, `.env` dirs,
site-packages), caches/builds (`node_modules`, `dist`, `build`, caches,
lockfiles), config (`.env`, `config.*`, manifests), and system/OS files.

Goal: code keeps answering 4 questions:
- Where does this behavior belong?
- Who owns this decision?
- What assumptions does it depend on?
- How is a failure investigated?

## The 8 lenses

| # | Lens | Signal | Move |
|---|------|--------|------|
| 1 | Ambiguity | Vague op name (`processOrder`), mixed responsibilities, meaning-encoding bool params, generic utils | Rename verb+object; split real responsibilities w/ failure boundaries; explicit states |
| 2 | Assumptions | Unenforced invariants: read-then-check uniqueness, 1-layer checks, rules only in comments | DB constraints as final guard; types; boundary validation; tests/observability |
| 3 | Ownership | Many callers write same state (`update(rec,{status})`); no legal-transition check | Named transition op (`markCaptured(id,ref)`); route changes through it |
| 4 | State space | Bool flags allow impossible combos; repeated defensive checks (`active&&!paused&&!cancelled`) | Explicit per-state shape; enforced transition map |
| 5 | Failure evidence | `throw "something went wrong"`; bare `log(error)`; conflated failure types | Structured ctx: ids, attempt, retry, correlationId, serialized error; keep reject/retry/reconcile/idempotent distinct |
| 6 | Abstractions | Shared helper growing flags/hooks; caller-specific branches | Split; remove params; return logic to caller; duplicate small unstable code |
| 7 | Temporary code | Flags/compat/migration paths w/o exit condition or owner | Require: removal event, owner, proof metric, deletion risk |
| 8 | Next change | Business rule in controller/layer soup; likely change spans layers | Extract owned boundary; test: change local, quick, isolated |

## Limits (avoid over-application)

- Duplication OK while shared behavior unclear; explicit state = ceremony for trivial 2-state feature; temp branch OK during real migration. Check ownership, not existence.
- Abstraction criterion: behavior changes for same reasons — not similar-looking code.
- Logging: write for future investigator; more ≠ better.
- Don't predict the future; keep likely changes local.

## Workflow A — Health audit

1. Scope 1 module/area (ask if not given).
2. Read entry points, then core files: naming, states, errors, helpers, flags.
3. Walk 8 lenses. Record per finding: location, lens, risk, concrete fix.
4. Report ranked by risk (wrong-behavior/hard-to-investigate first, polish last).
5. Report only — stop, don't refactor.

Finding format:
```
[SEV] [LENS] file:line — problem
  stake: why it matters
  fix: what to change
```
SEV: `blocking` | `should-fix` | `nit`.

## Workflow B — Diff/PR review

1. Read changed lines only; surrounding context only if needed to judge.
2. Flag only what the change introduces/touches. Pre-existing smells = side note, not blocker.
3. Check lenses, esp.: new ambiguity, wider state space, ownerless write, hidden assumption, temp branch w/o exit.
4. Comment per problem: SEV + suggested shape.

## Advanced

Detail per lens (signals/moves/limits): `references/habits.md` — load only if a lens is unclear.
