# WORKED EXAMPLE — 5 bước trên Function LiveGuardian (rút gọn)

Ví dụ làm mẫu cho `sample/input/LD_SWE1_LiveGuardian_SRS.md` (6 scenario) dẫn tới Section 5 trong `sample/output/LD_SWE1_LiveGuardian_SRS.md`. Dạng văn bản thuần; mỗi bảng tương ứng một bước của skill. Gate xác nhận của chủ dự án không mô phỏng ở đây — mỗi bước là kết quả đề xuất "Khuyến nghị: Đồng ý".

Viết tắt: GA = `LD_GuardianAlert_UC_001`, MP = `LD_MandatoryPhrase_UC_001`.

## STEP 1 — Behavior / Action / Data

| Scenario | Behavior | Action | Data | Nguồn thấy Behavior |
| --- | --- | --- | --- | --- |
| GA_SC_MAIN_001 | Flash Screen Border | Display UI | Red Border Flash | Then |
| GA_SC_MAIN_001 | Display Alert Banner | Display UI | Alert Banner | Then |
| GA_SC_MAIN_001 | Vibrate Device | Control Hardware | 200 ms Vibration Pulse | Then |
| GA_SC_MAIN_001 | Record Violation Event | Write Data | Violation Event (BR-004: matched text only) | Output Data/Data |
| GA_SC_MAIN_001 | Look Up Phrase In Rule Index | Hold Data | Rule Index | UC Description + When |
| GA_SC_MAIN_002 | Display Alert Banner | Display UI | Yellow Banner | Then |
| GA_SC_MAIN_002 | Not Vibrate | (phủ định) | — | Then |
| GA_SC_MAIN_002 | Record Violation Event | Write Data | Violation Event | Output Data/Data |
| GA_SC_MAIN_002 | Look Up Phrase In Rule Index | Hold Data | Rule Index | UC Description + When |
| GA_SC_ALTERNATE_001 | Suppress Repeated Alert | Hold Data | Last Alert Time Per Term | Input Data + AC |
| GA_SC_EDGE_001 | Match One-Syllable Term Exactly | Hold Data | Rule Index | UC Description + When |
| GA_SC_EXCEPTION_001 | Pause Guardian | Change State | Guardian State | Then |
| GA_SC_EXCEPTION_001 | Display Fallback Suggestion | Display UI | Fallback Banner | Then |
| GA_SC_EXCEPTION_001 | Record ASR Error Count | Write Data | Technical Log Entry | Output Data/Data |
| MP_SC_MAIN_001 | Display Reminder Card | Display UI | Blue Card | Then |
| MP_SC_MAIN_001 | Track Mandatory Phrase Status | Hold Data | Recognition Status (15 phút) | Input Data + AC |
| MP_SC_MAIN_001 | Record Mandatory Event | Write Data | Mandatory Event | Output Data/Data |

## STEP 2 — Environment Group / Resource (và Behavior bị loại)

| Behavior | Kết quả | Quy tắc |
| --- | --- | --- |
| Flash Screen Border, Display Alert Banner, Display Fallback Suggestion, Display Reminder Card | Không impact | 2d: vẽ UI của chính app (viền nhấp nháy ≤3 lần/giây, banner, thẻ xanh) |
| Not Vibrate (GA_SC_MAIN_002) | Không impact | 2f: yêu cầu phủ định thuần (không phải luật cứng) |
| Pause Guardian | Không impact | 2g: đổi biến trạng thái, không giữ tập dữ liệu |
| Microphone active (Input Data, mọi scenario) | Không impact; Owned elsewhere → LiveSessionLifecycle | 2e: micro và Foreground Service (microphone) do function khác sở hữu (2.2 Out of Scope) |
| Vibrate Device | Hardware → Vibration Motor | 2a/2b |
| Look Up Phrase In Rule Index, Suppress Repeated Alert, Match One-Syllable Term Exactly, Track Mandatory Phrase Status | Memory / Storage → RAM | 2g: giữ chỉ mục + trạng thái theo từng từ/câu suốt phiên (FR-LIVE-005, Condition §3.1 #1) |
| Record Violation Event, Record Mandatory Event | Memory / Storage → Room / SQLite database | 2a (SRS §7.1: violation_events, mandatory_events) |
| Record Violation Event (BR-004: chỉ cụm khớp, không âm thanh/transcript) | Memory / Storage → Room / SQLite database (entry Constraint) | 2f: luật cứng giới hạn resource |
| Record ASR Error Count | Memory / Storage → Internal storage (app-private files) | 2a; nơi lưu log kỹ thuật là giả định A-006 |
| AC "within 300 ms (p95)" + NFR-PERF-001 (MAIN_001, MAIN_002) | Hardware → CPU (SoC compute) | 2h: ngân sách thời gian thực viết ra trong nguồn; giả định A-004 |
| Network | Không có entry; 5.3 = No impact identified | Live Mode chạy offline (SRS §6) |
| Operating System | Không có entry; 5.2 = No impact identified | Không thêm service/quyền/audio focus/chạy nền riêng |

## STEP 3 — Impact Type / Severity (tra bảng 3c)

| Bảng (subsection) | Impact Type | Bằng chứng Constraint | Severity | Lý do Severity |
| --- | --- | --- | --- | --- |
| 5.1.1 Vibration Motor | Usage | — | Low | Usage luôn Low |
| 5.1.2 CPU (SoC compute) | Constraint | C1: AC "within 300 ms (p95)" (NFR-PERF-001) | High | H-a: SC_MAIN_001 có Priority = Critical |
| 5.4.1 RAM | Usage | — | Low | Usage luôn Low |
| 5.4.2 Room / SQLite database | Usage | — | Low | Usage luôn Low |
| 5.4.3 Room / SQLite database | Constraint | C3: AC 4 + BR-004 "no audio and no full transcript" | High | H-a (MAIN_001 Critical) và H-b (BR-004) |
| 5.4.4 Internal storage (app-private files) | Usage | — | Low | Usage luôn Low |

## STEP 4 — Risk

| Bảng | Risk | Lens | Căn cứ trong scenario/nguồn |
| --- | --- | --- | --- |
| 5.1.1 Vibration Motor | Nhiễu cơ học do xung rung lọt vào micro đang hoạt động | 1 | Output Audio: "Microphone remains active" trong lúc rung; micro tích hợp cùng thân máy (giả định A-003) |
| 5.1.2 CPU | Nóng máy, throttling nhiệt kéo dài độ trễ cảnh báo | 1 | Description "for the whole LIVE session" + Condition #1 (ASR đang chạy liên tục) |
| 5.4.1 RAM | None identified | — | Một tập dữ liệu theo phiên nạp lúc bắt đầu phiên (IF-DICT-RULES), không có cấp phát lặp |
| 5.4.2 Room (Usage) | None identified | — | Mỗi scenario ghi một hàng nhỏ; ALTERNATE_001 chặn báo lặp cùng từ trong 10 giây |
| 5.4.3 Room (Constraint) | Âm thanh/transcript đầy đủ có thể bị lưu, vi phạm BR-004 | 1 | AC 4; luồng ASR chứa cả câu, không chỉ cụm khớp |
| 5.4.4 Internal storage | None identified | — | Một mục log mỗi lần chuyển FALLBACK, không mô tả ghi lặp |

## STEP 5 — Gộp bảng và Requirement ID

| Bảng | Requirement ID (số scenario) | Ghi chú gộp |
| --- | --- | --- |
| 5.1.1 Vibration Motor | GA_SC_MAIN_001 (1) | MAIN_002 không rung (2f) nên không có trong bảng |
| 5.1.2 CPU | GA_SC_MAIN_001, GA_SC_MAIN_002 (2) | Hai scenario có AC 300 ms |
| 5.4.1 RAM | GA_SC_MAIN_001, MAIN_002, ALTERNATE_001, EDGE_001 rồi `<hr>` rồi MP_SC_MAIN_001 (5) | `<hr>` ngăn Feature GuardianAlert và MandatoryPhrase |
| 5.4.2 Room (Usage) | GA_SC_MAIN_001, MAIN_002 rồi `<hr>` rồi MP_SC_MAIN_001 (3) | Cùng Resource + Impact Type → 1 bảng |
| 5.4.3 Room (Constraint) | GA_SC_MAIN_001 (1) | Cùng Resource nhưng khác Impact Type → bảng riêng |
| 5.4.4 Internal storage | GA_SC_EXCEPTION_001 (1) | |
| 5.2, 5.3 | — | `set-no-impact` với lý do bám phân tích STEP 2 |

Ma trận phủ: 6/6 scenario được trích ít nhất một lần; `--exempt` rỗng (không có scenario nào hoàn toàn không có impact trong mẫu này).
