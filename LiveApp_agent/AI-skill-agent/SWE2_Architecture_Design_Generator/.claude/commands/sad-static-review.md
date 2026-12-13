---
description: Review the static design (2.1–2.4: components, relationships, interfaces) of a LiveApp SWE.2 SAD against the SRS, the QA Log and Android API facts, following rules/SWE2_Static_Design_Review_Viewpoints.md. Writes intermediate data tables DT-00…DT-13 + a findings report under ../../docs/REVIEW/. Read-only on the SAD. Usage: /sad-static-review [SAD_FILE]
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Agent, AskUserQuestion
---

# SWE.2 SAD — Static Design Review

Review the **static design** of a SWE.2 SAD (2.1 Component Model [T-CMP tables], 2.2 Component Descriptions, 2.3 Component Relationships, 2.4 Interface Definition) in three viewpoint groups: A. Block, B. Relationship, C. Interface. Section 3.1 is used as input data (which block is used for what).

- **Shared protocol:** [`.claude/commands/sad-review-common.md`](sad-review-common.md) — hard rules, common inputs, intermediate data handling, progress / resume, finding format, report header, general subagent rules. Read it fully before starting; it applies to this skill entirely.
- **Checklist (the only one):** [`rules/SWE2_Static_Design_Review_Viewpoints.md`](../../rules/SWE2_Static_Design_Review_Viewpoints.md). This skill defines the **order, inputs, outputs and report sections**. The **method of each viewpoint (ST-xx)** is the one written in the rules file, including the closed decisions D1–D10 and the E.4 "not assumed true" list.
- The dynamic review (3.1 matrices + T-SEQ) is a separate skill, `/sad-dynamic-review`; it reuses the tables written here.
- **No external specs.** There is no FW interface spec, baseline tag or source repository. 2.4 is designed by the SAD author and recorded in the QA Log as `A-nnn`; group C checks it for consistency, feasibility and honest `Origin`, and checks `ANDROID` rows against real Android APIs (known facts, no network). Everything is text: no image or `.puml` exists to review.

---

## Invocation

```
/sad-static-review
/sad-static-review ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
/sad-static-review sample/docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
```

No argument → list the SAD files found (`../../docs/SWE.2/LD_SWE2_SAD_*.md`, `sample/docs/SWE.2/LD_SWE2_SAD_*.md`, `output/*SAD*.md`) and ask which one to review. This is the only case where the skill asks before running.

---

## Inputs

The common inputs of `sad-review-common.md` (SAD, SRS, QA Log, registry, profile, Android API knowledge). Static-specific points:
- Step 0: read the QA Log `Assumptions` table; every `DESIGNED` / `EF-CONTRACT` row of 2.4 must find its `A-nnn` there (ST-C3).
- ST-A3 / ST-A4 reason from the SRS and Android practice (audio, FGS, notification, vibration, wake lock, media key, Room, Supabase, Play Billing); no source code exists to read.
- ST-C1 uses Android API facts only (existence, signature, API level, permission, deprecation); not sure → `Confirm`, and list it under "Không kiểm tra được".

---

## Outputs

| Output | Path |
|---|---|
| Intermediate data DT-00 … DT-13 | `../../docs/REVIEW/<SAD_stem>/static/00_scope.md` … `13_interface_check.md` |
| Subagent partial results | `../../docs/REVIEW/<SAD_stem>/static/_parts/` |
| Progress (for resume) | `../../docs/REVIEW/<SAD_stem>/static/_progress.md` |
| Report | `../../docs/REVIEW/<SAD_stem>_static_review_<YYYYMMDD>.md` |

Every DT file starts with the version header required by the rules file (SAD path + version / revision, SRS file + version, QA Log + number of `A-nnn`, registry, review date, missing sources).

---

## Steps

### Step 0 — Setup (ST-A0)

1. Read `sad-review-common.md` and the rules file fully.
2. Resolve the inputs (SAD, SRS, QA Log, registry). Missing QA Log or registry → record in DT-00 and continue.
3. Identify the function: SAD title (`LD_SWE2_SAD_<Function>`), its UC / Scenario list in the SRS, the S01–S14 screens it touches (SRS §5.1) and the FR / NFR / BR it implements.
4. Write **DT-00** (scope, sources, missing sources and their impact). Create `_progress.md`.
5. **DT-03 mechanically** (no LLM): `py -3 tools/sad_dynamic_tools.py extract-dt03 --sad <SAD> --review ../../docs/REVIEW/<SAD_stem>` → `static/03_mapping_extract.md` (one `MAP-nnnn` row per matrix step × component cell). Read it by rows when needed; add the "Screen liên quan" values you find in ST-A1. Placeholder matrices (`*To be completed.*`) are skipped and listed in the header: report them as "Không kiểm tra được" for the scenarios concerned.

### Step 1 — A.1 Xác định đủ block (ST-A1 … ST-A7)

Run ST-A1 to ST-A6 exactly as written in the rules file, and write:

| Viewpoint | Table |
|---|---|
| ST-A1 | DT-01 (`SCR-`, `TRN-`) |
| ST-A2 | DT-04 (`NEED-`) |
| ST-A3 | DT-05 (`DEP-`) |
| ST-A4 | DT-06 (`PLT-`) |
| ST-A5, ST-A6 | DT-07 (`TRG-`, `CND-`) |

(DT-02 `IF-` is started here from the 2.4 rows the scenarios use and completed in Step 4; DT-03 comes from Step 0.) Then run ST-A7: build **DT-08** (`BLK-`) from DT-01 … DT-07 and SAD 2.1 / 2.2, and record the findings.

### Step 2 — A.2 Đúng chức năng nhiệm vụ (ST-A8 … ST-A17)

Run ST-A8 to ST-A16 as written, and write:
- **DT-09** (`RSP-`): ST-A8 to ST-A12.
- **DT-10** (`STA-`): ST-A13.
- **DT-11** (`PRM-`): ST-A16 (Android manifest / runtime permissions, FGS type).
- Identity columns of **DT-08**: ST-A15.

ST-A14 produces findings only. Then run ST-A17 (consolidation) and record the findings.

### Step 3 — B. Quan hệ (ST-B0 … ST-B8)

Run ST-B0 to ST-B7 as written, and write **DT-12** (`REL-`, `PAIR-`, `INIT-`). Check every relation against the matrix of ST-B4 (columns: Relationship Type of 2.3, layers of ST-A9, decisions D1–D10). Then run ST-B8 (consolidation) and record the findings.

### Step 4 — C. Interface (ST-C0 … ST-C5)

Run ST-C0 to ST-C5 as written:
- **ST-C0:** complete **DT-02** (`IF-`) for every row of SAD 2.4 (Origin, confirming source `A-nnn` / Android API, API level, permission, deprecation, `2.4.1` data types).
- **ST-C1:** verify every `ANDROID` row against the real Android API (class / method / package / parameters / API level vs minSdk 28 / permission / deprecation).
- **ST-C2:** missing interfaces (from DT-12 `REL-` / `PAIR-`, DT-03 `MAP-`, DT-04 `NEED-`, DT-07 `TRG-` / `CND-` and the T-SEQ blocks), extra rows, wrong Provider / Consumer / Package / Purpose, name differences between 3.1 / T-SEQ / 2.3 and 2.4.
- **ST-C3:** Origin honesty (`DESIGNED A-nnn` / `EF-CONTRACT A-nnn` present in the QA Log; no invented `ANDROID` API; no `Origin` missing).
- **ST-C4:** signature quality (stable, minimal, testable, `suspend` / `Flow` based, get-vs-event rule D9) and the Edge Function contracts of `2.4.1` (C-1, C-2, D3, D6).
- **ST-C5:** write **DT-13** (`IFC-`): one row per 2.4 row (`IFC-nn` = row nn of 2.4) + one row per missing interface. Record the findings.

Group C reuses the A / B tables; it does not rebuild them. A finding of A / B whose root cause is a wrong interface stays in A / B; add the `IFC-` rows to its `Dữ liệu:` line instead of writing a second finding.

**Subagents:** when 2.4 has many `ANDROID` rows (about 40 or more), see "Subagents" below.

### Step 5 — Report

1. Merge findings with the same root cause. Number them per the common file (Severity, then group A.1 → A.2 → B → C).
2. Write the report: common header (title "Static Design Review", viewpoints = static rules file, intermediate data = `static/`), then the sections below, then "Không kiểm tra được".
3. Run `py -3 tools/sad_dynamic_tools.py check-ids --sad <SAD> <report> ../../docs/REVIEW/<SAD_stem>/static/0*.md` and fix the abbreviated or unknown IDs it reports.
4. Mark `_progress.md` as done.
5. Give the user the end-of-run summary of the common file.

Report sections:

```markdown
## A.1 Xác định đủ block
### F01 — ...
## A.2 Đúng chức năng nhiệm vụ
## B. Quan hệ
## C. Interface
### Fnn — ...
(no own finding → write "Không có finding riêng" and list the rows merged into A/B findings)
```

---

## Subagents

General rules: `sad-review-common.md`. The static review is light enough for the main agent; use subagents only for:

- **ST-C1 on a large 2.4 (about 40+ `ANDROID` rows):** one subagent per ~30 rows. Input: the 2.4 row numbers (+ SAD line) and the DT-02 column specification. Output `_parts/DT02_<n>.md`: per row, the facts "class / method exists", "parameters and return type", "API level", "permission / FGS type", "deprecated / restricted", each with "chắc" or "không chắc". The subagent never concludes; "không chắc" rows become `Confirm` / "Không kiểm tra được" chosen by the main agent.
- **DT-04 / DT-07 on a very long SRS (many UC):** one subagent per UC group, with the row-selection rule "one row per need / trigger / condition literally stated or implied by a Given / When / Then; copy the Scenario ID; do not draw conclusions".

Conclusions (ST-A7, ST-A17, ST-B8, ST-C5) are drawn by the main agent only.
