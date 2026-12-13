# Bước 2: Match Given ↔ Then, Scenario ↔ NFR, Validate

## Nhiệm vụ
Với mỗi atom "✅ cần match" của Bước 1, tìm Scenario khác có **Then / Output State** tạo ra đúng state/data/service đó; đối chiếu NFR mục 4; ghi mọi quyết định vào `output/_work/decisions.json`; chạy Validation V1–V7. Chưa ghi gì vào SRS ở bước này.

## Công cụ phụ (chỉ là gợi ý, KHÔNG phải quyết định)
```
py -3 -I tools/dep_scan.py candidates --files <mọi file SRS> --scope <file trong scope> [--sc <SC_ID> ...]
```
In, cho từng atom cần match, các scenario ứng viên (xếp: trùng `khóa = giá trị` của Output State > câu chữ xuất hiện trong Then > trùng từ khóa) kèm `Input State` của ứng viên. Scenario chỉ **giữ nguyên** state (Input = Output cho khóa đó) bị loại. Quyết định cuối là phán đoán ngữ nghĩa của agent + chủ dự án.

## Cách match
1. Quét **Then / Output State của mọi scenario khác trong corpus** (mọi file, kể cả ngoài scope). Link chéo file dùng ID scenario đầy đủ.
2. Đúng 1 nguồn khớp → link: `A → B`, kèm Type (State / Data / Activation / Service), kèm số atom của A.
   Ví dụ: Given(GuardianAlert MAIN_001) "Session state = LIVE" ← Then(LivePrecheck MAIN_001) `Session state = LIVE` → `State`.
3. Nhiều nguồn khớp:
   - Ưu tiên **MAIN của UC sở hữu mục tiêu** đó (không chọn EXCEPTION/EDGE trừ khi Given nói đang ở trạng thái lỗi/biên — vd "Session state = FALLBACK" ← EXCEPTION của Guardian là đúng vì chính nó đặt FALLBACK).
   - **Cùng UC có nhiều MAIN** → lấy MAIN số nhỏ nhất (A-005).
   - **Quy tắc L1 — state phiên đa nguồn** (vd `Session state = LIVE` do *Bắt đầu Live*, *Resume sau FALLBACK*, *Resume sau PAUSED_INTERRUPTED* cùng đặt): chọn nguồn có `Input State` là **tiền thân trong state machine (SRS nguồn §5.2) trên đường ngắn nhất từ trạng thái khởi tạo** — tức *Bắt đầu Live* (PRECHECK → LIVE), không phải các Resume (chúng chỉ quay lại LIVE sau khi đã LIVE rồi rời đi) (A-004). Liệt kê các ứng viên còn lại trong Output để chủ dự án thấy.
   - Hết quy tắc vẫn ≥ 2 ứng viên khác UC, không có cách phân xử → chọn phương án khuyến nghị, ghi `A-nnn` + Q-code; **không gộp, không hỏi lặp**.
4. Không có nguồn nào (đã quét toàn corpus):

| Loại atom | Kết cục |
|---|---|
| Data existence / Service availability | **Coverage Gap**: `"<atom>" (Data\|Service): GAP Q-spec-nn` (ghi Q vào QA Log; thường là việc của Function chưa viết) |
| External state | `None` + ghi chú "Lưu ý riêng" (mặc định, kể cả khi không biết nguồn) |
| Context-provided (thực thể EXT-… ở 2.1, vd EXT-DICT giữ từ điển, OS cấp quyền mic) | `None` + ghi chú ghi tên EXT-id; **không phải Gap** (A-006) |
| Nguồn thuộc Function chưa có file (F02 SessionSetup, F04 PreCheck, F06 TimelinePlanner...) | Đưa vào bảng **Pending cross-file** (atom, Function dự kiến, FR nguồn); Dependency tạm `None` hoặc Gap tuỳ loại; chạy lại một phần khi file xuất hiện |

**Out-of-scope ≠ Coverage Gap:** nguồn nằm ngoài scope nhưng có trong corpus → link bình thường (ghi chú "nguồn ngoài scope, không cập nhật Dependency của nó").

**Chỉ trích scenario, không trích UC; không self-reference; mỗi đích tối đa một lần/ô** (gộp nhiều atom cùng đích vào một link: `atoms: [1,2,3]`).

## Xử lý Dependency đã có sẵn (pre-filled, kể cả `None` điền tay)
Không mặc định tin — luôn re-validate Given ↔ Then. Phân loại P1 (tập đích không đổi) / P2 (đổi: bổ sung link thiếu · loại over-link · đổi đích); `dep_scan compare` đếm ở Bước 3.

**Phép thử sibling over-link (lỗi phổ biến nhất):** *Phần Given được viện dẫn làm lý do có xuất hiện **riêng** trong Then(B) không, hay chỉ là tiền điều kiện chung mà nhiều scenario khác cũng đòi?* Chỉ là tiền điều kiện chung → link không có cơ sở.
Ví dụ LiveApp: `LivePrecheck_UC_001_SC_ALTERNATE_002` ("start after override") trỏ `…_SC_MAIN_001` cùng UC. Given(ALT_002) = "the override dialog is displayed" — do `…_SC_ALTERNATE_001` (mở hộp thoại override) tạo ra; MAIN_001 chỉ có chung tiền điều kiện "PreCheck state". → **Over-link, đổi đích sang ALTERNATE_001** (P2 "retargeted"), không chỉ xoá.
Mỗi link pre-filled: ✅ đúng → giữ · ❌ sai → báo lý do, đề xuất xoá/đổi đích · ⚠️ đúng một phần (sai Type/thiếu atom) → báo và sửa. Báo cáo pre-filled tách riêng khỏi link mới.

**`None` điền tay phải kiểm lại:** có thể che một dependency chéo file (vd LiveInterruption MAIN_001 "Resume Live" điền `None` nhưng Given cần `Session state = FALLBACK` do Guardian đặt).

## Cấm suy diễn
- Không coi Then "gần giống" là nguồn khi ngữ nghĩa chưa khớp rõ; không link vì "cùng Feature/UC".
- Không tạo vòng: match ra A→B mà đã có B→…→A ở mức scenario hoặc UC → **dừng, báo chủ dự án chọn hướng** kèm khuyến nghị (tiêu chí: hướng khớp state machine §5.2). Vòng ở mức **file** chỉ là *info* (xử lý theo thứ tự UC, xem graph).
- Không coi scenario chỉ giữ nguyên state là nguồn.

## Scenario ↔ NFR (mục 4 — chỉ khi corpus có NFR thật)
**Test 2 điều kiện (cả hai phải đúng):**
1. **Trùng ngưỡng:** AC của A có giá trị đo được khớp threshold của NFR N.
2. **Trùng phạm vi áp dụng:** Given/When của A đúng là tình huống/trigger mà Description của N nêu.

Chỉ trùng điều kiện 1 → **không link**. Case LiveApp: `LD_NFR_PERFORMANCE_003` nêu *hai* ngưỡng — khởi động nguội ≤ 3 s và tải model ASR ≤ 5 s. Scenario "bấm Start → ASR running trong ≤ 5 s" chỉ link ngưỡng 5 s (phạm vi: tải model ASR); gán nó với ngưỡng 3 s (phạm vi: mở app) là sai. Mẫu khác: AC "cảnh báo hiển thị ≤ 300 ms (p95) sau partial result" → `LD_NFR_PERFORMANCE_001`; "ASR tự khởi động lại ≤ 2 s" → `LD_NFR_RELIABILITY_001`.
Format: `<NFR_ID> (NFR-Timing|NFR-Reliability|NFR-Security|NFR-Usability|NFR-Resource|NFR-Maintainability) — <ngưỡng + phạm vi áp dụng>`; Type theo nhóm mục 4 (4.1 Performance=Timing, 4.2 Reliability, 4.3 Security/Privacy, 4.4 Usability, 4.5 Resource, 4.6 Maintainability).
Không NFR nào khớp → **không phải Coverage Gap**; NFR không scenario nào dùng → bảng "NFR không áp dụng" ở report (info `I-NFR-UNUSED`).

## Ghi quyết định: `output/_work/decisions.json`
Mỗi scenario trong scope đúng một mục (khóa = SC_ID đầy đủ); số atom lấy từ bảng Bước 1:
```
{"LD_GuardianAlert_UC_001_SC_MAIN_001": {
   "links": [{"to": "LD_LivePrecheck_UC_001_SC_MAIN_001", "type": "State", "atoms": [1, 2, 3]}],
   "nfr":   [{"to": "LD_NFR_PERFORMANCE_001", "type": "NFR-Timing", "note": "partial result to alert display ≤ 300 ms (p95)"}]},
 "LD_MandatoryPhrase_UC_001_SC_MAIN_001": {
   "links": [{"to": "LD_LivePrecheck_UC_001_SC_MAIN_001", "type": "State", "atoms": [1, 2, 3]}],
   "gaps":  [{"atom": 4, "type": "Data", "q": "Q-spec-01"}]},
 "LD_LivePrecheck_UC_001_SC_EXCEPTION_001": {"none": true}}
```
`none: true` không đi cùng links/nfr/gaps. Công cụ (Bước 3) tự **copy nguyên văn** atom Given vào ô — không gõ lại Given bằng tay.

## Validation V1–V7 (bắt buộc trước Bước 3)
Để có số liệu mà chưa ghi gì vào `output/`: `build-mapping` → `update_dependency_field.py --outdir output/_work/draft` → `dep_scan graph --files output/_work/draft/*.md --swe2-view` (lệnh đầy đủ ở `03_output.md`). Bản nháp chỉ là vùng đệm; số trong báo cáo cuối **chỉ** lấy từ công cụ, sau khi chủ dự án duyệt.

| # | Check | Tiêu chí pass |
|---|---|---|
| V1 | Given non-trivial có nguồn | Mọi atom cần match có link, Gap, hoặc `None` có lý do (External / Context-provided / Pending) |
| V2 | Không vòng | Không chu trình ở mức scenario và UC (E-CYCLE-SC/UC); vòng mức file = info; vòng trong góc nhìn per-file của SWE.2 = warn (`W-SWE2-CYCLE`) |
| V3 | Không over-link | Mỗi link trích được Given + Then cụ thể; đã chạy phép thử sibling; link cùng UC được liệt kê để kiểm lại ("same-UC links") |
| V4 | Truy vết được | Mọi ID tồn tại trong corpus, đúng grammar (không E-FORMAT/E-DANGLING/E-UCREF/E-SELF/E-DUPREF/E-TYPE) |
| V5 | Coverage Gap đầy đủ | Mọi Data/Service không nguồn có `GAP Q-…`; Q-code có trong QA Log |
| V6 | NFR đã kiểm | Mọi scenario có AC ngưỡng đo được đã chạy test 2 điều kiện; mọi NFR được link ≥ 1 scenario hoặc nằm trong bảng "NFR không áp dụng". Corpus không có NFR thật → N/A |
| V7 | Tương thích consumer | `check_srs.py --known-ids` 0 lỗi/0 W-DEP; không còn `T.B.D` trong Dependency; chỉ dòng `\| Dependency \|` đổi; `get_dependency_graph.py` (SWE.2) chạy được trên từng file |

Verdict mẫu:
```
✅ V1 — 14/14 atom cần match đã có nguồn, Gap hoặc None có lý do
❌ V2 — Vòng scenario: LD_A_UC_001_SC_MAIN_001 → LD_B_UC_001_SC_MAIN_001 → LD_A_UC_001_SC_MAIN_001 (chủ dự án chọn hướng)
⚠️ V3 — LD_LivePrecheck_UC_001_SC_ALTERNATE_002 → …_MAIN_001 chỉ dựa trên tiền điều kiện chung; đề xuất đổi đích sang …_ALTERNATE_001
```

## Output Bước 2
1. Bảng link (scenario → đích, Type, atom Given, Then trích) — tách "link mới" và "pre-filled đã re-validate".
2. Danh sách Coverage Gap + **Pending cross-file** + "Lưu ý riêng" (None có lý do).
3. Bảng NFR (link, không áp dụng).
4. Verdict N✅ M⚠️ K❌ (K > 0 → hỏi chủ dự án trước, không tự chọn).
5. `decisions.json` bản nháp + các `A-nnn` / `Q-…-nn` mới cho QA Log.

**Chờ chủ dự án xác nhận dependency map → sang Bước 3.**
