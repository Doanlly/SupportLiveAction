---
description: Review the dynamic design (3.1 Scenario Realization — Initialization, scenario matrices, T-SEQ sequences) of a LiveApp SWE.2 SAD against the SRS and the static review data, following rules/SWE2_Dynamic_Design_Review_Viewpoints.md. Checks single scenarios, steps, sequences and the interaction between scenarios. Writes intermediate data tables DD-00…DD-09 + a findings report under ../../docs/REVIEW/. Read-only on the SAD. Usage: /sad-dynamic-review [SAD_FILE]
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Agent, AskUserQuestion
---

# SWE.2 SAD — Dynamic Design Review

Review the **dynamic design** of a SWE.2 SAD: section 3.1 Scenario Realization (3.1.1 Initialization, the Scenario-Components mapping matrices and the **T-SEQ** sequence blocks `#### Sequence: …`, format `rules/sad-text-format.md` §5) in four viewpoint groups:
- **E. Scenario coverage** — 3.1 vs SRS.
- **F. Step realization** — each step of each matrix.
- **G. Sequence (T-SEQ)** — each sequence table vs its matrix and the 2.2 / 2.3 / 2.4 tables.
- **H. Interaction between scenarios** — shared state (session state machine), triggers, concurrency, resource lifecycle (FGS, `AudioRecord`, audio focus, wake lock, collectors), interface consistency, screen graph, impact on other functions.

Sections 3.2 / 3.3 / 3.4 are out of scope (group I, not defined yet).

- **Shared protocol:** [`.claude/commands/sad-review-common.md`](sad-review-common.md) — hard rules, common inputs, intermediate data handling, progress / resume, finding format, report header, general subagent rules. Read it fully before starting; it applies to this skill entirely.
- **Checklist (the only one):** [`rules/SWE2_Dynamic_Design_Review_Viewpoints.md`](../../rules/SWE2_Dynamic_Design_Review_Viewpoints.md), including its closed decisions DD1–DD5 and the D1–D10 of the static rules file. This skill defines the **order, inputs, outputs and report sections**. The **method of each viewpoint (SD-xx)** is the one written in the rules file.
- **Prerequisite:** the static review data of the same SAD (`/sad-static-review`). See Step 0 for the fallback.
- **Text only:** there is no image, `.puml` or diagram file. `DIAGRAM_MODE=text`; the tool does not parse `.puml` (dormant mode).

---

## Invocation

```
/sad-dynamic-review
/sad-dynamic-review ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
/sad-dynamic-review sample/docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
```

No argument → list the SAD files found (`../../docs/SWE.2/LD_SWE2_SAD_*.md`, `sample/docs/SWE.2/LD_SWE2_SAD_*.md`, `output/*SAD*.md`) and ask which one to review. This is the only case where the skill asks before running.

---

## Inputs

The common inputs of `sad-review-common.md`, plus:

| Input | Where to look |
|---|---|
| T-SEQ sequences | The `#### Sequence: <SEQ_ID> — … (Scenario: <SC_ID>)` blocks inside the SAD (sections `3.1.N.T.S.2`). Placeholders `<!-- SEQUENCE: … -->` + `*To be completed.*` count as "not designed" (SD-E1). |
| Static review data | `../../docs/REVIEW/<SAD_stem>/static/` — DT-01, 02, 03, 07, 08, 09, 10, 12, 13 (DT-03, 08, 12, 13 and the static report are read by `tools/sad_dynamic_tools.py`) |
| Static review report | `../../docs/REVIEW/<SAD_stem>_static_review_<YYYYMMDD>.md` (latest) — findings referenced under DD2 |
| SADs of other functions | `../../docs/SWE.2/LD_SWE2_SAD_*.md` — only for SD-H7 |

---

## Outputs

| Output | Path |
|---|---|
| Intermediate data DD-00 … DD-09 | `../../docs/REVIEW/<SAD_stem>/dynamic/00_scope.md` … `09_screen_graph.md` |
| Packs (tool) | `…/dynamic/_packs/pack_<n>.md`, `index.md` |
| LLM outputs, anomalies, rules | `…/dynamic/_parts/llm_<n>.md`, `anomalies.md`, `conclusions.json` |
| Progress (for resume) | `…/dynamic/_progress.md` |
| Report | `../../docs/REVIEW/<SAD_stem>_dynamic_review_<YYYYMMDD>.md` |

Every DD file starts with the version header required by the rules file (SAD, SRS, number of T-SEQ blocks / filled matrices / placeholders, static data used and which tables were derived from the SAD, review date, missing sources).

---

## Steps

### Step 0 — Setup (SD-E0)

1. Read `sad-review-common.md` and the dynamic rules file fully. From the static rules file read **only**: "Quyết định đã chốt" (D1–D10) with the E.4 list, § Severity, § Type, the layer table of ST-A9 and the matrix of ST-B4 (locate them with `grep -n "^#\|^| D[0-9]\|^\*\*ST-A9\|^\*\*ST-B4\|^\*\*\"KHÔNG"`). Do not read the rest of the static rules.
2. Resolve the inputs (SAD, SRS, QA Log, registry).
3. **Check the static data (DD4):**
   - `static/` exists and has DT-01, DT-02, DT-03, DT-07, DT-08, DT-09, DT-10, DT-12, DT-13, and their headers match the current SAD, SRS and QA Log.
   - Missing or outdated → run the static review steps that build those tables first (per `/sad-static-review`, rebuild only the tables whose sources changed). If that is not possible in this run, continue: the tool derives DT-03 (matrices), DT-08 (2.2), DT-12 (2.3) and DT-13 (`IFC-nn` = row nn of 2.4) from the SAD and says so in every DD header; conclusions that rest on a derived table without an independent standard are `Confirm`. Record what was rebuilt or derived in DD-00. Do not stop to ask.
4. **Build the mechanical data** (no LLM tokens):
   ```
   py -3 tools/sad_dynamic_tools.py build --sad <SAD> [--srs <SRS>] [--review ../../docs/REVIEW/<SAD_stem>]
   ```
   `--srs` and `--review` default from the workspace layout (`../SWE.1/LD_SWE1_<Function>_SRS.md`, `../REVIEW/<SAD_stem>` relative to the SAD). It writes DD-01 … DD-04 with every fact column the script can fill, and the compact per-UC packs `dynamic/_packs/pack_<n>.md` + `_packs/index.md` (scenario count, `MAP-` rows, KB per pack). See "What the tool fills" below.
5. Write **DD-00** (scope, static data used / derived, pack list from `_packs/index.md`, static findings for DD2, placeholders found). Create `_progress.md`.

### Step 0.5 — Analyse the packs (LLM)

The LLM reads **only the packs**, never the full SAD / SRS / DT-03. A pack already contains, per scenario: SRS Given / When / Then / Input / Output Data; matrix Input / Output State and steps with `STP-` IDs and interfaces; T-SEQ participants, input states, fragments, `ref`s (with the end state `Output:` of each target) and message rows; the automatic checks.

- **Who:** total `MAP-` rows ≤ 300 (or ≤ 2 packs) → the main agent reads the packs itself. Otherwise one subagent per pack, at most 6, launched in one message (rebuild with a larger `--max-pack-kb` if there are more than 6 packs). Prompt: see "Subagents".
- **Output per pack:** `dynamic/_parts/llm_<n>.md` containing
  1. a table with one row per `SCN-` of the pack:
     `| SCN | Scenario ID | Given ↔ Input State | When ↔ step 1 (component) | Then ↔ Output State cuối | Điều kiện được kiểm tra ở step |` — short cells (≤ 25 words); "Khớp" when nothing is missing;
  2. anomaly lines, one fact each, **only for what is wrong or doubtful**: `- [SD-xx] <IDs: SCN- / STP- / SEQ- / ARW- / #row>: <fact>` (viewpoints SD-E1 … SD-E3, SD-F1 … SD-F7, SD-G1 … SD-G4). No severity, no finding numbers, no "Đúng" lines.
- Then merge:
  ```
  py -3 tools/sad_dynamic_tools.py merge-llm --review ../../docs/REVIEW/<SAD_stem>
  ```
  → the 4 compare columns of DD-01 are filled and every anomaly line is collected in `dynamic/_parts/anomalies.md`. Rows reported "missing" (including placeholder scenarios) are completed by the main agent or the pack is re-run.

### Step 1 — E. Scenario coverage (SD-E1 … SD-E3)

Run SD-E1 to SD-E3 as written, from DD-01 and the `[SD-E…]` lines of `anomalies.md`. Record the findings (not yet numbered).

### Step 2 — F. Step realization (SD-F1 … SD-F7)

Run SD-F1 to SD-F7 as written, from the `[SD-F…]` lines of `anomalies.md` and the rows of DD-02 / DD-03 they cite (read rows by ID with `grep`, never the whole table). Apply DD2: steps affected by a static finding (column "Finding static liên quan", filled by the tool) get the reference, not a new finding. Verify a doubtful fact in the SAD line it cites before turning it into a finding. Record the findings.

### Step 3 — G. Sequence (SD-G1 … SD-G4)

Run SD-G1 to SD-G4 as written, from DD-04 (`SEQ-` facts and automatic `ARW-` rows), the `[SD-G…]` lines and the `ref` end states in the packs (DD1). Do not re-report syntax errors (`tools/verify_sequence.py` owns them). Record the findings.

### Step 4 — H. Interaction between scenarios (SD-H1 … SD-H7)

Run SD-H1 to SD-H7 as written, from DD-01 … DD-04, `anomalies.md` and the static tables, grouping scenarios by shared state / trigger / resource / interface (never pairwise over all scenarios). Use the session state machine of the dynamic rules file for SD-H1 / H4 / H6. Write by hand (small tables):

| Viewpoint | Table |
|---|---|
| SD-H1 | DD-05 (`STM-`) |
| SD-H2 | DD-06 (`TRX-`) |
| SD-H3 | DD-07 (`CNC-`) |
| SD-H4 | DD-08 (`LFC-`) |
| SD-H5 | DD-02 column "Nhất quán với scenario khác" (via `conclude` rules) |
| SD-H6 | DD-09 (`SGR-`) |
| SD-H7 | findings only |

Group H is done by the main agent (it needs the whole picture); no subagent. Record the findings.

### Step 5 — Conclusions and report

1. Merge findings with the same root cause, and merge with DD2 references. **Fix the final numbers now** (Severity, then group E → F → G → H) — before writing any table or the report — so that nothing has to be renumbered later.
2. Write `dynamic/_parts/conclusions.json` (one rule per finding: which `STP-` / scenarios / components / steps / interfaces, plus `dd01`, `dd03`, `seq`, `arw` entries; format in the tool's docstring) and run:
   ```
   py -3 tools/sad_dynamic_tools.py conclude --review ../../docs/REVIEW/<SAD_stem> --rules ../../docs/REVIEW/<SAD_stem>/dynamic/_parts/conclusions.json
   ```
   It fills every conclusion column (static rows → "Đã báo static Fxx", unmatched rows → "Đúng", `SEQ-` → "Khớp matrix (n message đối chiếu)" unless a rule says otherwise, placeholder scenarios → "Thiếu / chưa hoàn thành") and prints the "Đã báo ở static review" lines and the `STP-` rows per dynamic finding. To change a conclusion, change the JSON and re-run (idempotent); never edit the DD tables by hand. `build` overwrites DD-01 … DD-04: after a rebuild, re-run `merge-llm` and `conclude`.
3. Check a sample with `grep`: for each finding, at least one row of each scenario it covers; at least 3 "Đúng" rows per pack. Record the rules file and the sample in `_progress.md`.
4. Write the report: common header (title "Dynamic Design Review", viewpoints = dynamic rules file, intermediate data = `dynamic/`; add a row "Static data" with the static report used), the "Đã báo ở static review" lines printed by `conclude`, then the sections below, then "Không kiểm tra được".
5. Run `py -3 tools/sad_dynamic_tools.py check-ids --sad <SAD> --srs <SRS> <report> ../../docs/REVIEW/<SAD_stem>/dynamic/0*.md` and fix what it reports.
6. Mark `_progress.md` as done and give the user the end-of-run summary of the common file.

Report sections:

```markdown
## Đã báo ở static review
- F<nn> (static) — <title> — ảnh hưởng <n> step / <m> sequence (STP-…, SEQ-…)

## E. Scenario coverage
### F01 — ...
## F. Step realization
## G. Sequence (T-SEQ)
## H. Tương tác giữa các scenario
(no finding in a group → "Không có finding riêng" + one line on what was checked)
```

---

## What the tool fills

| Table | Filled by `build` | Left for the LLM / main agent |
|---|---|---|
| DD-01 | One row per SRS scenario (+ INIT, + matrix without SRS scenario), UC, type / SRS status, matrix (or "Placeholder") + SAD line, Sequence ID, T-SEQ line + message count | The 4 compare columns (from `llm_<n>.md`), "Kết luận" (`conclude`) |
| DD-02 | One row per `MAP-` row (`STP-nnnn` = `MAP-nnnn`): component, action (≤ 110 chars), owner (`BLK-` or Component ID), `IFC-nn` + interface, caller → callee and kind (Provider / Consumer of 2.4; Flow = publisher → subscriber; Android callback = framework → implementer), cause for receivers, relation (`REL-` or `2.3#n`) + ST-B4 cell, Output State after the step, static findings whose "Dữ liệu:" lists the `MAP-` / `IFC-` | "Nhất quán …" and "Kết luận F1 … F7" (`conclude`) |
| DD-03 | One row per matrix × component × state item of the Input State / Output State rows | "Owner", "Lưu bền?", "Kết luận" |
| DD-04 | One `SEQ-` per matrix: participants vs matrix columns and 2.2, fragments, `ref` targets (exists / not); `ARW-` rows for: matrix interface without a message (or the reverse; a message drawn only in a sequence reached through `ref` is not reported), sync `Args → Return` ≠ 2.4 return type, message not in 2.4, From / To not declared, unbalanced fragments or `opt`, Output State / Input States mismatch | Order / causality / `ref` condition mismatches (anomaly lines), "Kết luận" (`conclude`) |

---

## Token economy

- Never read a whole generated table (DD-01 … DD-04, the packs of other parts, DT-03): read rows by ID with `grep` / line ranges.
- Never re-extract 3.1 or the SRS into tables: the tool does it.
- The LLM writes only the DD-01 compare cells, anomaly lines, DD-05 … DD-09, `conclusions.json` and the report.
- Read a SAD line only to verify a specific fact before it becomes a finding.

---

## Subagents

General rules: `sad-review-common.md`. Used only in Step 0.5, one per pack (see "Who"). Every subagent gets the same prompt, with its pack number:

> Goal: analyse pack `<n>` of the dynamic review of `<SAD>` and record facts only.
> READ-ONLY — never edit any input file. Record facts with evidence. Draw no conclusions and write no findings.
> Read only `../../docs/REVIEW/<SAD_stem>/dynamic/_packs/pack_<n>.md` (and, if needed to confirm one fact, the single SAD line it cites). Do not read the SRS, the SAD or the static tables in full.
> For each scenario of the pack: compare SRS Given / When / Then / Input / Output Data with the matrix Input State, step 1, the final Output State and the steps that check each condition (ignore the common precondition "session is LIVE" / "offline", DD5); check the causal chain of the steps (each receiver has a sender, Flow collectors / callbacks come after registration, an asynchronous result has a step, state is changed by its owner, a loop / timer has an owner and a stop condition, SRS timing and exception branches are present, the 300 ms path has no blocking step); compare the T-SEQ with the matrix (participants, message order / sender / receiver / label / `Kind`, `Args → Return`, fragments vs matrix conditions, `ref` target end state `Output:` vs the `Input States:` the scenario assumes).
> Write `../../docs/REVIEW/<SAD_stem>/dynamic/_parts/llm_<n>.md`: the table `| SCN | Scenario ID | Given ↔ Input State | When ↔ step 1 (component) | Then ↔ Output State cuối | Điều kiện được kiểm tra ở step |` (one row per `SCN-`, short cells, "Khớp" when nothing is missing), then anomaly lines `- [SD-xx] <IDs>: <fact>` only for what is wrong or doubtful (no "Đúng" lines, no severity, no finding numbers).
> Scenario / Sequence / UC IDs always in full, exactly as in the pack (never `SC_MAIN_001`, `SQ_001`, `UC_00x`). Temporary files only in `<scratchpad>/sad-review/dyn_<n>/`.
> Reply with: number of rows, number of anomaly lines.

The main agent checks each `llm_<n>.md` (one row per `SCN-` of the pack, column count, full IDs) before `merge-llm`; a failing part is re-run, and what was normalized is recorded in `_progress.md`.

## Conclusions

Conclusions (all SD-xx, especially group H) are drawn by the main agent only: analyse (Steps 1–4), then fill the conclusion columns with `conclude` rules (Step 5). A row matched by no rule gets "Đúng" — allowed only because every scenario was analysed through its pack.
