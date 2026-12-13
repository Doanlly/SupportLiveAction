# SAD Review — Shared Protocol

Shared rules of the SAD review skills. **Not a standalone skill**: it is read by
- `/sad-static-review` — static design review (2.1–2.4), rules `rules/SWE2_Static_Design_Review_Viewpoints.md`;
- `/sad-dynamic-review` — dynamic design review (3.1: matrices + T-SEQ sequences), rules `rules/SWE2_Dynamic_Design_Review_Viewpoints.md`.

Each skill defines its own scope, steps, intermediate tables and report sections. Everything below applies to both, unless the skill says otherwise. Project context: `_COMMON/LIVEAPP_PROFILE.md` (read first). The SAD is text-only (`rules/sad-text-format.md`): there is no image or `.puml` to review; evidence is always a table row of the SAD.

- **Language:** chat with the user in Vietnamese. Report and data tables are written in Vietnamese; API names, class names, IDs and file paths stay verbatim.
- **Rules file = the only checklist.** The method of each viewpoint is the one written in the skill's rules file. Read it fully before starting and follow it exactly. Do not copy, shorten or reinterpret it in the skill.
- **Python on Windows:** run tools with `py -3 tools/<tool>.py …` (UTF-8 stdout, no network, stdlib only).

---

## Hard rules

1. **Read-only.** Never edit the SAD, SRS, QA Log, registry or any other file under `../../docs/` (the only writes are the review outputs under `../../docs/REVIEW/`). Never edit files under `input/`.
2. **Run end-to-end to the report without stopping for review.** Only stop and ask when the review cannot continue at all (SAD not found, function cannot be identified). A missing source never stops the review: record it in the scope table (DT-00 / DD-00) and mark the affected conclusions `Confirm` / `Question` and "Không kiểm tra được".
3. **Closed decisions** (the table "Quyết định đã chốt" of the rules file — D1…D10 and, for the dynamic review, DD1…DD5 — plus the E.4 "not assumed true" list) are enforced as law. Never raise them as questions.
4. **Design content only.** Never report wording, formatting, numbering style, table layout, template or language quality.
5. **Evidence or no finding.** Every finding cites the SAD location (section + line, or sequence + `#` row) and the evidence: SRS ID (`FR-/NFR-/BR-/C-`, UC / Scenario ID), QA Log item (`A-nnn`, `Q-…`), or the Android API (class / method / API level / permission, from developer.android.com — known facts, never looked up on the network). Not conclusive → `Type: Confirm` or `Type: Question`. A finding that claims something is **missing** (no message, no relation, no interface, no step) must also state where it was searched and that every equivalent form was considered (both directions of a 2.3 pair — ST-B7; every row with both participants and every `ref` — SD-G2); if an equivalent form is not ruled out, do not report it as `Defect`.
6. **Merge same root cause.** The same defect at several places = one finding listing all places.
7. **No spec documents exist.** Interfaces of 2.4 are designed by the SAD author (agent) and recorded as `A-nnn` in the QA Log. Review them for consistency, feasibility and honest `Origin` (static group C); never ask for FW specs, baselines, tags or source repositories, and never check against them.

---

## Common inputs

Look in the workspace folders first (paths relative to the agent folder), then in the argument.

| Input | Where to look |
|---|---|
| SAD | Argument; none → `../../docs/SWE.2/LD_SWE2_SAD_*.md` (also `sample/docs/SWE.2/` when testing) |
| SRS (SWE.1) | `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md` (`<Function>` = SAD file name after `LD_SWE2_SAD_`) |
| QA Log | `../../docs/SWE.2/QA/<Function>_QA_Log.md` — Assumptions `A-nnn`, open questions `Q-…` |
| Component registry | `../../docs/SWE.2/_work/component_registry.md` (Component ID, Layer, Type, Package) |
| Project profile | `_COMMON/LIVEAPP_PROFILE.md` (constraints C-1…C-4, BR-004, NFR-PERF-001, session states) · `rules/sad-text-format.md` (SAD / T-SEQ format) |
| Source requirements | `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ …md` — only to read the text of an SRS reference (`FR-…`, S01–S14 §5.1, state machine §5.2) when SWE.1 does not carry it; read by `grep` on the ID, never whole |
| Android API facts | Knowledge of developer.android.com (class, method, API level, permission, deprecation); minSdk 28, recommended 31+. No network. Not sure → `Confirm` / "Không kiểm tra được" |
| SADs of other functions | `../../docs/SWE.2/LD_SWE2_SAD_*.md` — only for SD-H7 |

The user may name a specific input file in the command (e.g. `(QA Log: <path>)`); use it instead of searching. Missing QA Log → record in DT-00; the `Origin` / `A-nnn` checks of ST-C0 / ST-C3 become `Confirm`.

---

## Intermediate data

- Each skill writes its tables to `../../docs/REVIEW/<SAD_stem>/<static|dynamic>/`, with the file names, ID prefixes and columns exactly as in its rules file (section "Dữ liệu trung gian"). `<SAD_stem>` = SAD file name without `.md`.
- Every table file starts with the version header required by the rules file.
- If the folder already exists from an earlier run: compare its headers with the current sources. Rebuild the tables whose sources changed (column "Phụ thuộc" of the rules file). Keep existing row IDs; mark removed rows "Đã bỏ" instead of deleting them.
- If an existing table lacks a column that the rules file added later, put the value in the "Ghi chú" column (or in the table that uses it) and record it in `_progress.md`; a new review builds the table with the full columns.
- Subagent partial results go to `<folder>/_parts/`.

---

## Token economy

Large reviews are expensive mainly when the LLM copies data that a script can produce. Always:
- **Script what is mechanical.** Extracting tables from the SAD / SRS, looking up IDs, counting, checking that IDs exist, applying conclusions by rule and checking full IDs are done with `tools/sad_dynamic_tools.py` (`extract-dt03`, `build`, `merge-llm`, `conclude`, `check-ids`) or a short script, not by the LLM writing rows.
- **Read rows, not files.** Never read a whole generated table (DT-03, DD-01 … DD-04) or a whole SAD / SRS when only some rows are needed: use `grep` / line ranges by ID.
- **LLM output = judgement only.** Subagents return short facts / anomaly lines with IDs, not full tables; the main agent writes findings, small tables and the report.
- **Fix finding numbers before writing them** into tables or the report; never renumber with text replacement over tables.
- **Never edit generated tables by hand**: change the input (rules JSON, pack output) and re-run the tool.

---

## Progress and resume

`<folder>/_progress.md` holds: the current step, the tables already completed, the finding count so far, and the last finding number used.

Update it after each step. **When resuming after a context compaction, read `_progress.md`, the skill file and this file first**, then continue from the recorded step (see the general rule in CLAUDE.md).

---

## Finding format (mandatory)

Each finding = a heading, a `Dữ liệu:` line, then the finding comment in a ` ```text ` fence. In the comment, each field is on its own line, in this order. Exactly one value for Severity and for Type (definitions: static rules file § Severity, § Type).

````markdown
### F09 — <short title>

Dữ liệu: <row IDs of the intermediate tables, e.g. BLK-07, REL-03 / STP-0123, SEQ-02>

```text
Severity: Serious
Type: Defect
Description: [ST-B4] <short, plain summary: what the issue is>
  Chi tiết: <full statement of the defect: what the SAD says vs what the SRS / QA Log / Android API says>
  Vị trí: <SAD section / line(s), e.g. 2.3 #10 (L266), 3.1.2.1.1.1 step 5 (L356); sequence + `#` row>
  Bằng chứng: <SRS Scenario ID + field / QA Log A-nnn / decision D1 / Android API class.method + API level>
  Hậu quả runtime: <what goes wrong in software built from this design>
Suggestion: <concrete fix; may span several lines>
```
````

Example of the first lines (illustrative, not from a real review):

```text
Description: [ST-B4] SAD cho GuardianEngine (Domain) gọi thẳng Vibrator.vibrate, phá D1: Domain phải đi qua port AlertSink do Domain sở hữu.
  Chi tiết: 2.3 #10 ghi "GuardianEngine → Vibrator, Platform API Dependency"; Vibrator.vibrate là API Android (2.4 #9) nên Domain phải import Android, trái D1 và khiến Matcher / Guardian không unit test thuần Kotlin được.
```

Rules:
- `Dữ liệu:` is outside the finding comment: one line right under the heading, before the fence. It lists every intermediate-table row ID the finding is based on (the reviewer's trace; not part of the comment sent to the author).
- `Severity:` is exactly one of `Fatal`, `Serious`, `Medium`, `Cosmetic`. `Type:` is exactly one of `Defect`, `Confirm`, `Question`, `Request`. Write only the value; never the `# …` list.
- `Description:` always starts with the viewpoint ID in brackets (`[ST-xx]` static, `[SD-xx]` dynamic), followed by a **short summary**:
  - One sentence (about 30 words at most) that the SAD author understands at first read, without opening the evidence.
  - Says what is wrong in the design, in plain terms: which block / step / scenario, and what is missing, wrong or inconsistent.
  - No file paths, line numbers, long API signatures or ID lists: these go in `Chi tiết` / `Vị trí` / `Bằng chứng`.
  - Not a copy of the heading.
- The continuation lines (`Chi tiết`, `Vị trí`, `Bằng chứng`, `Hậu quả runtime`) are indented by 2 spaces and stay part of Description.
- The finding comment is read by the SAD author: write "theo SRS <ID>", "theo QA Log A-nnn", "theo API Android (<class>.<method>, API <n>)" — never bare "theo spec" or "theo baseline".
- `Suggestion:` holds the fix. For `Type: Confirm` / `Question`, it holds the concrete question to the author, and the fix to apply for each possible answer.
- **Scenario / Sequence / UC IDs are always written in full**, exactly as in the SRS / SAD (e.g. `LD_LiveGuardian_UC_001_SC_MAIN_001`, `LD_LiveGuardian_UC_001_SQ_001`, `LD_LiveGuardian_UC_001`), so the author can search for them. This applies to the whole report and every intermediate table (cells and notes):
  - No alias of the function, no dropped prefix (`UC_001_SC_…`, `SC_MAIN_001`, `SQ_001`), no placeholder (`UC_00x`).
  - Lists and ranges repeat the full ID for each item: `…_UC_001_SC_MAIN_001 / …_UC_001_SC_ALTERNATE_001`, not `…_SC_MAIN_001 / ALTERNATE_001`.
  - Exception: `INIT` for 3.1.1 Initialization in the Scenario ID column of the tables.
- Numbering: sort by Severity (Fatal → Serious → Medium → Cosmetic), then by viewpoint group in the order of the rules file; number `F01`, `F02`, … The report keeps the findings under their group section.

---

## Report header and common sections

```markdown
# <Static|Dynamic> Design Review — <SAD file name>

| Item | Value |
|---|---|
| SAD | <path> (<version / revision>) |
| SRS | <path> (<version>) |
| QA Log | <path> (<n> assumptions A-nnn, <m> open Q-…) |
| Viewpoints | <rules file> |
| Intermediate data | ../../docs/REVIEW/<SAD_stem>/<static|dynamic>/ |
| Date | <YYYY-MM-DD> |

## Tóm tắt
<counts table Severity × Type; 3–5 lines on the main problems>

<group sections — defined by the skill>

## Không kiểm tra được
- <item> — <reason / missing source>
```

At the end of a run, give the user in chat: the report path, counts by Severity × Type, the 3–5 most severe findings (one line each), and the "Không kiểm tra được" items.

---

## Subagents (general rules)

Use subagents only for bulky extractions listed in the skill. At most 6 subagents, launched in one message.

Each subagent prompt must contain:
- The goal.
- The file and line range, or the list of scenarios / pack numbers / 2.4 rows it handles.
- The column specification of each table it fills, copied from the rules file.
- The partial output path of each table: `<folder>/_parts/<table>_<n>.md`.
- "READ-ONLY — never edit any input file."
- "Record facts with evidence. Draw no conclusions and write no findings."
- Its own temporary folder: `<scratchpad>/sad-review/<table>_<n>/` (or the name given by the skill, e.g. `dyn_<n>`). The subagent writes temporary scripts and files only there, and never reads, writes or deletes anything in another subagent's folder or in the scratchpad root.
- The row-selection rules of its tables (defined in the skill), copied word for word, identical for every subagent of the same table.

The main agent checks the parts before merging. If a part does not follow the rules (extra rows or columns, different format), the main agent normalizes it, or re-runs that subagent, and records what was normalized in `_progress.md`.

Subagents use temporary row IDs. The main agent merges, de-duplicates, assigns the final IDs, and draws every conclusion. Conclusions are never delegated.
