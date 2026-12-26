# SWE.2 Fix Brief — apply PROP-02 and fix the review findings (2026-12-21)

You are a sub-agent of the SWE.2 coordinator. The 14 SADs were reviewed (28 reports, 237 findings, no Fatal). The coordinator has grouped the cross-SAD patterns into one package (`_work/SHARED_PORT_FIX_PROPOSAL.md`, decisions `A-SP-48..A-SP-64` in `QA/SharedPorts_QA_Log.md`, ports in `_work/shared_ports.md` v1.2). The project owner asked for the SADs to be fixed now. Your job: fix the SAD (one Function) you are assigned, using the review reports as the defect list and PROP-02 as the law. Do not re-decide A-SP-48..64; decide only local details.

## 0. Hard rules (same as `ALIGNMENT_BRIEF.md` section 0; read it and `SWE2_WRITING_BRIEF.md` sections 3, 4, 8, 8b first)
- Never send anything to anyone. Local files only. Text only (no diagram files or markers). No personal paths, no secrets, no real prices, no API key.
- Do not ask the user (AskUserQuestion is forbidden). Choose the recommended option and log it as `A-Fnn-2nn` (numbers from 200 up; continue after the highest `A-Fnn-2nn` you already wrote). PD-09: the owner gives ideas, the agent decides.
- Edit ONLY your SAD, your QA Log, your `_work/registry_additions/<Function>.md` and your new `QA/fix_logs/<Function>_FIX_LOG.md`. Never edit `shared_ports.md`, `component_registry.md`, `SharedPorts_QA_Log.md`, SRS files (`docs/SWE.1`), review reports (`docs/REVIEW`) or another Function's files. If you need a change there, put it in your final report (section "Cần điều phối").
- Run every Python with `py -3 -B -I -X utf8` from `C:\AZ_Project\LiveApp\AI-skill-agent\SWE2_Architecture_Design_Generator`. Do not leave `__pycache__`. Use the existing writers (`tools/fill_sad_parts.py`, `write_matrix.py`, `write_sequence.py`, `update_sad_toc.py`) for matrix and T-SEQ changes. Scratch files in `docs/SWE.2/_work/_tmp/<YourName>/`; delete the folder at the end. Long Python with Vietnamese text: write it to a file in your scratch folder, do not inline it in a very long shell command.
- A backup of every SAD before the fixes is in the coordinator's scratchpad; do not use it. Keep your own edits small and re-run the checks often.
- Origin of a row that equals a shared port must be `DESIGNED A-SP-nn` with the exact signature in `shared_ports.md` v1.2 (the amended rows SP-02, SP-08, SP-12, SP-13, SP-14, SP-15, SP-20 and the new rows SP-28..31 included). In the SAD do not cite SWE.1 IDs `A-Fnn-0nn` (write "SRS Qn").
- New components: only ids from `component_registry.md` (it now has `CMP-CORE-LSH`, `CMP-CORE-ASG`, `CMP-APP-INIT`, `CMP-CORE-RTS`) or your own additions file.
- Keep the SAD complete: every SRS scenario has one matrix and one T-SEQ; changed participants and messages must still satisfy `verify_sequence --strict`; refresh 2.4.2 and the TOC. Bump the version (1.0.3) and add a Record of change line "2026-12-21 PROP-02 and review fixes".

## 1. Inputs (read in this order)
1. `docs/SWE.2/_work/SHARED_PORT_FIX_PROPOSAL.md` (decisions, owner answers section 4, scope section 5) and the rows A-SP-48..64.
2. Your two reports: `docs/REVIEW/LD_SWE2_SAD_<Function>_static_review_20261217.md` and `..._dynamic_review_20261217.md` (each finding `### Fnn — title` with severity, evidence and a recommended fix). Read the whole of each. The intermediate tables in `docs/REVIEW/LD_SWE2_SAD_<Function>/` are only for lookups.
3. Your SAD, SRS (`docs/SWE.1/LD_SWE1_<Function>_SRS.md`), QA Log, and the SAD of another Function only for the signature of a port you call (grep, do not read it all).

## 2. Scope of the fixes
- Every Serious finding: fix it, or write in the FIX_LOG why it cannot be fixed in the SAD (for example it needs an SRS change; then also open a `Q-spec` row in your QA Log and call it `SRS-CR` in the log).
- Medium Defect and Confirm: fix. Medium Request and Question: decide, then fix if the fix is direct; else record the decision as `A-Fnn-2nn`.
- Cosmetic: fix when it is a one-line change.
- A finding that belongs to another SAD (the report says "xem SAD Fxx"): apply only your side. If the other side must change too, it is either covered by A-SP-48..64 (then both agents apply it) or goes in "Cần điều phối".
- Findings already marked "đã báo ở static" in the dynamic report are fixed once.
- Open owner questions of your QA Log (`Q-spec`, `Q-beh`, `Q-des`, `Q-if`): answer them as PROP-02 section 4 does (answers listed there are law). For the others choose the recommended option and close the row (Status = `Closed`, Change note = `2026-12-21: quyết định theo PD-09, A-Fnn-2nn`). A question about money, a fixed cost, personal data leaving the device or a hard constraint keeps its row `Open` with Phản hồi = "Mặc định đã chọn (A-Fnn-2nn), chờ chủ dự án xác nhận" and is listed in your report.
- Not in scope: new features, SRS edits, renaming frozen ports, rewriting parts the reviews did not touch.

## 3. Decision checklist by SAD (apply the ones that concern you; the decision text is in the QA rows)
- **A-SP-48** no component injects `LiveEngine` except Presentation classes of `ui` and `AppStartInitializer`; engines and every consumer of `LiveActivityGate` use `LiveStateReader` / `LiveActivityGate` (provider `LiveStateHolder`). Change 2.1/2.2 relations, 2.4 rows and the steps that read `LiveEngine.state()` or `isLive()`. F10: `LiveEngine` writes through `LiveStateWriter.publish`.
- **A-SP-49** `ReportRepository` input = `EndedHandover` (with `mandatoryStatus`), `ViolationRepository`, `MilestoneResultRepository`, `SessionRepository`; `ViolationEvent.replacement`; `GuardianEngine.disarm()` is `suspend` and never writes `missed`; `ReportRepository.createFor` derives MISSED. Concerns F11, F08, F10, F07, F09, F12.
- **A-SP-50** INIT refs: F07, F08, F09, F10, F14 have INIT sequences with several exit steps; write `Step 1 only` / `Steps 1 to k only` in the Note of every `ref [<Function>_INIT_SQ_001]` row, k = the last opening step of the screen that scenario uses (the tool `tools/fix_init_ref_steps.py` skipped them). Other `ref` rows without a step limit that the report names: add `Step n` / `Steps n to m`. F01, F02, F06, F12 are already done by the tool; do not repeat.
- **A-SP-51** `awaitLoaded()`, `AppStartGate.await()` before stamping `ownerId` or reading consent or plan; `PreCheckService.scanText` returns `Result`, failure = "not checked", never clean. Concerns F01, F02, F04, F09, F13, F14.
- **A-SP-52** quota units (quarter-turn). F13, F03.
- **A-SP-53** edges into S13 `plan`. F14, F02, F03, F13, F01.
- **A-SP-54** start and end order of LIVE. F10 (owner), F08, F07, F09, F11.
- **A-SP-55** only F10 calls `AsrEngine.start/stop`. F07, F10.
- **A-SP-56** `ServiceCompat.startForeground`, `FgsController`. F10.
- **A-SP-57..59** user tables, sync race, wipe, consent. F01 (owner), and a one-line note in F02, F06, F09, F10, F14 ("system operations of table T are done by `UserTableDao`; the table spec is ... `sync = false`").
- **A-SP-60/61** `NavTarget`, `ReturnTargetStore`, Google credential through the Screen. F01 (owner), F03, F13, F10, F14.
- **A-SP-62** recovery offer on S03. F02 (consumer), F10 (provider).
- **A-SP-63** every dialog outcome has an event; dialog visibility from `UiState`. F04, F06, F10, any SAD with dialogs.

## 4. Mechanics
- Editing a T-SEQ or matrix: use the writers; a scenario's matrix and T-SEQ must tell the same story (Input States / Output / numbers of steps). After a change in a shared message, grep the whole SAD for the old name; leftovers fail `check_sad`.
- Adding a branch (error path): add rows to the T-SEQ with `alt [cond]` / `else [cond]` / `end` fragments and the Output lines; update the matrix column of the scenario.
- Do not invent SRS text. Strings shown to users: use SRS strings; if none exists, write short Vietnamese strings, give them a string key, and record `A-Fnn-2nn` ("string chưa có trong SRS").
- Numbers (time budgets, sizes) are design budgets, not measurements: say so.

## 5. Self-check (all must be 0 errors, 0 warnings, 0 pending)
```
py -3 -B -I -X utf8 tools/check_sad.py --sad ../../docs/SWE.2/LD_SWE2_SAD_<F>.md --srs ../../docs/SWE.1/LD_SWE1_<F>_SRS.md --qa ../../docs/SWE.2/QA/<F>_QA_Log.md --function <F> --additions ../../docs/SWE.2/_work/registry_additions/<F>.md --shared-qa ../../docs/SWE.2/QA/SharedPorts_QA_Log.md
py -3 -B -I -X utf8 tools/verify_sequence.py --sad ../../docs/SWE.2/LD_SWE2_SAD_<F>.md --all --strict
py -3 -B -I -X utf8 tools/get_sequence_index.py --sad ../../docs/SWE.2/LD_SWE2_SAD_<F>.md --pending-only
```
(check the exact flags with `--help`). Also grep your SAD for: `.puml`, `C:\Users`, `đã được rà soát pháp lý`, and for any leftover of the old forms: `returnRoute: String`, `GuardianEngine.disarm(): Unit` without `suspend`, `LiveEngine` injected into an engine.

## 6. FIX_LOG (`docs/SWE.2/QA/fix_logs/<Function>_FIX_LOG.md`, create the folder if missing)
Vietnamese. Header with Function, SAD version, date. One table: `Finding | Mức | Kiểu | Trạng thái (Đã sửa / Đã quyết / Chưa sửa) | Sửa ở đâu (mục SAD, scenario, A-Fnn-2nn) | Ghi chú`. Every finding of both reports appears once (use the report numbering, prefix S for static and D for dynamic: S01, D01…). Then a list "Câu hỏi đã trả lời" (Q row → decision) and "Chưa sửa và lý do".

## 7. Final report (Vietnamese, short)
Per SAD: counts (findings fixed / decided / not fixed), the new `A-Fnn-2nn` range, Q rows closed, rows and scenarios changed, check results, "Cần điều phối" (changes needed in shared files or other SADs), and any limit you hit. Do not paste the SAD.
