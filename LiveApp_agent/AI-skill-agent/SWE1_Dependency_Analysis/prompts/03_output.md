# Bước 3: Ghi field Dependency, xuất Report + Graph (văn bản), QA Log

## Nhiệm vụ
Từ `decisions.json` đã được chủ dự án duyệt ở Bước 2:
1. Ghi field **Dependency** vào bản sao SRS trong `output/` (file nguồn giữ nguyên).
2. Xuất **báo cáo chính** (`templates/dependency_report_template.md`) và **file đồ thị văn bản riêng** (`templates/dependency_graph_template.md`).
3. Cập nhật **QA Log** (`A-nnn`, `Q-…-nn`) và chạy kiểm tương thích consumer (V7).
Mọi con số trong báo cáo lấy từ công cụ (`dep_scan graph`, `dep_scan compare`, `check_srs.py`), không đếm bằng trí nhớ. Không dùng mermaid/PlantUML/ảnh (DIAGRAM_MODE=text).

## 1. Ghi field Dependency
Giá trị ô `Dependency` theo grammar của `SKILL.md` (máy đọc được; mỗi mã `LD_…` trong ô = một dependency với SWE.2). Chỉ sửa dòng `| Dependency |`.

Self-consistency trước khi ghi (kiểm lập luận, không phải kiểm cơ học):
- [ ] External state / Context-provided không có nguồn → `None` (không chuyển thành Gap chỉ vì "chưa rõ nguồn"); Data/Service không nguồn → `GAP Q-…`. Không lẫn hai loại.
- [ ] Mỗi over-link bị loại có trích dẫn cụ thể theo phép thử sibling (`02_match.md`).
- [ ] `decisions.json` khớp đúng bảng đã duyệt; số mục = N scenario trong scope.
- [ ] SC_ID không trùng (Bước 0 đã chặn); atom trong `decisions.json` đánh số đúng bảng Bước 1.

Các lệnh (Windows; từ thư mục skill; `<files>` = mọi file SRS của corpus, `<scope>` = file được cập nhật):
```
py -3 -I tools/dep_scan.py build-mapping --files <files> --decisions output/_work/decisions.json --out output/_work/mapping.json
py -3 -I tools/update_dependency_field.py --files <scope> --mapping output/_work/mapping.json --corpus <files ngoài scope> --dry-run
py -3 -I tools/update_dependency_field.py --files <scope> --mapping output/_work/mapping.json --outdir output --corpus <files ngoài scope>
```
- `build-mapping` copy Given **nguyên văn** từ atom (thay `;`→`,`, `"`→`'`, `|`→`/`); báo lỗi nếu số atom sai, đích trùng, `none` lẫn link.
- `update_dependency_field.py` neo theo SC_ID đầy đủ (nhiều file), kiểm grammar, từ chối ghi khi có lỗi (trừ `--partial`), ghi **bản sao cùng tên** vào `--outdir` và xác nhận chỉ dòng `| Dependency |` thay đổi. Dòng kết quả phải là `OK update N/N`. Không có `--outdir` mà đường dẫn nằm trong thư mục tên `input` → bị chặn.
- Chạy `--dry-run` trước; có lỗi thì sửa `decisions.json`, build lại, không sửa tay `mapping.json`.

Báo chủ dự án: "Đã cập nhật field Dependency cho N/N scenario trong K file."

## 2. Phân loại hoàn thành (dùng `dep_scan graph --sections stats`)
| Nhóm | Nhận biết trên ô Dependency | Ký hiệu |
|---|---|---|
| Không cần Dependency | `None` | A |
| Đã xác định đầy đủ | chỉ có link (scenario và/hoặc NFR) | B |
| Xác định được một phần | link + ít nhất một `GAP Q-…` | C |
| Chưa xác định được | chỉ `GAP Q-…`, không link | D |
| Kiểu cũ (chỉ ID, không grammar) | ID trần như bản umbrella | L (cảnh báo W-LEGACY; chuyển sang grammar) |
| Chưa xử lý / sai | `T.B.D` hoặc sai định dạng | X (phải = 0 khi xong) |

`A+B+C+D+L+X = N`. Pre-filled (so **trước/sau**): `py -3 -I tools/dep_scan.py compare --before <file nguồn> --after <file output>` → P (đã có giá trị khác `T.B.D`), P1 (tập đích không đổi), P2 (đổi: link thiếu được bổ sung / over-link loại / đổi đích). `P = P1 + P2`.

## 3. Báo cáo chính `output/LD_SWE1_Dependency_Report_<YYYYMMDD>.md`
Dùng `templates/dependency_report_template.md`. Quy tắc:
- Giữ phần "Giải thích nhanh"; dùng thuật ngữ tiếng Việt của template, không dùng từ nội bộ (over-link, Coverage Gap…) mà không giải thích.
- Số liệu mục 1 từ `dep_scan graph --sections stats,checks`; mục 5 từ `checks` + `check_srs.py`.
- **Mục 2** liệt kê đủ từng cặp, không gộp placeholder; nhóm theo nguồn; > 8 nguồn thì thêm mục lục nguồn; link chéo file ghi rõ file nguồn.
- **Mục 3** chỉ khi P > 0; **P2 liệt kê đầy đủ từng scenario** (tổng dòng = P2), nêu dạng lỗi (missing link added / over-link removed / retargeted).
- **Mục 4**: Gap theo loại điều kiện + số scenario chính xác; bảng "Lưu ý riêng" (External/Context-provided → `None`); bảng **Pending cross-file** (Function chưa có file); bảng "NFR không áp dụng" (I-NFR-UNUSED + NFR bị loại vì sai phạm vi). Bỏ bảng nào không có dòng.
- **Mục 5**: V1–V7, mỗi dòng nói rõ kiểm gì + kết quả cụ thể. **Mục 6** (Q&A) chỉ khi từng dừng hỏi quyết định thật; ghi câu hỏi, quyết định, SC_ID, mã `A-nnn`. **Mục 7**: chỉ trỏ sang file Graph.
- Không dùng `~` hay số ước lượng.

## 4. Đồ thị văn bản `output/LD_SWE1_Dependency_Graph_<YYYYMMDD>.md`
Dùng `templates/dependency_graph_template.md`. Dán **nguyên văn** kết quả:
```
py -3 -I tools/dep_scan.py graph --files <files output + file ngoài scope> --sections edges,adj,uc,files,chains,same,swe2 --out output/_work/graph_body.md
```
(`--split auto`: ≤ 30 scenario có link → một danh sách; lớn hơn → tách theo Feature + một bảng chỉ quan hệ xuyên Feature. `--format json` nếu cần máy đọc.) Phần Chain chỉ hiển thị chuỗi dài nhất mỗi Feature, ghi số chuỗi ngắn hơn đã lược. Đồ thị là **bảng cạnh + adjacency list**, không ảnh. Thêm vào đầu file một dòng khuyến nghị **thứ tự xử lý UC/Function cho SWE.2** (từ mục "Recommended UC processing order"; nếu file-level có vòng → nói "không có thứ tự file, theo thứ tự UC").

## 5. Vị trí & tên file
```
output/
  LD_SWE1_<Function>_SRS.md                  bản sao (cùng tên với file nguồn) đã điền Dependency
  LD_SWE1_Dependency_Report_<YYYYMMDD>.md    báo cáo chính
  LD_SWE1_Dependency_Graph_<YYYYMMDD>.md     đồ thị văn bản
  _work/ decisions.json, mapping.json, store.json, known_ids.txt, draft/, graph_body.md
```
Sau khi chủ dự án duyệt toàn bộ kết quả mới được **đưa** các SRS đã cập nhật về `docs/SWE.1/` (thay file cùng tên) và Report/Graph về `docs/SWE.1/_work/`; skill không tự commit/push, không gửi đi đâu. `output/` đã có file trùng tên từ lần trước và chủ dự án muốn chạy lại → ghi đè; muốn giữ cả hai → hậu tố do chủ dự án chỉ định.

## 6. QA Log
Ghi vào `docs/SWE.1/QA/LD_SWE1_QA_Log.md` (Function = `Dependency`; **nối thêm**, không đè mục cũ; số tiếp theo `A-nnn`/`Q-…-nn` chưa dùng). Mỗi quyết định không hiển nhiên (chọn nguồn theo L1, MAIN số nhỏ nhất, Context-provided→None, chấp nhận vòng SWE.2…) là một `ASSUMPTION A-nnn` (Assumption · Rationale · Rejected alternatives · Impact · Status) + Q-code; Gap → `Q-spec-nn` (câu hỏi cho Function chưa viết hoặc SRS mơ hồ); lựa chọn về hành vi runtime (nguồn của state đa nguồn, vòng SWE.2) → `Q-beh-nn`; `Q-prod-nn` chỉ cho quyết định sản phẩm (T.B.D của chủ dự án). Giao thức chung: `SWE1_Requirements_Analysis/.claude/commands/qa-log.md`. Mẫu: `sample/output/LD_SWE1_QA_Log_sample.md`.

## Self-check (chạy trước khi báo hoàn tất; fail mục nào → sửa rồi mới báo)
0. `OK update N/N` (X = Y = N); không có `FAILED`.
1. Số dòng `| ID |` = số dòng `| Dependency |` mỗi file output = số scenario của file.
2. A+B+C+D+L+X = N (từ `stats`); **L = 0 và X = 0**; không còn `T.B.D` trong ô Dependency (`dep_scan extract` đếm lớp X).
3. `py -3 -I ../SWE1_Requirements_Analysis/tools/check_srs.py <file output> --known-ids output/_work/known_ids.txt` → 0 lỗi, 0 W-DEP, cho **từng file** (đường dẫn tới umbrella tuỳ cách đặt thư mục; không sửa file của umbrella).
4. File nguồn không đổi (so sánh băm/`compare`); `dep_scan graph` → 0 error; I-/W- đã giải thích trong báo cáo.
5. Nếu P > 0: số dòng bảng P2 ở báo cáo = P2.
6. `py -3 -I <SWE2>/tools/get_dependency_graph.py --file <file output>` chạy được (chỉ đọc; đây là hợp đồng với SWE.2; nó chỉ thấy cạnh trong cùng file).
7. Không còn khối mermaid/PlantUML/ảnh; đã xoá `__pycache__`.

## Điều kiện hoàn thành
Không tự commit/push. Tổng kết cuối:
```
Đã cập nhật Dependency cho N/N scenario trong K file
Không cần: A | Đầy đủ: B | Một phần: C | Chưa xác định: D | Kiểu cũ: L | Chưa xử lý: X
Điền sẵn: P (giữ đúng: P1, sửa: P2)
Báo cáo: <đường dẫn> · Đồ thị: <đường dẫn> · QA Log: <đường dẫn>
```
**Hỏi chủ dự án:** "Xác nhận hoàn tất Dependency Analysis và đưa kết quả về `docs/SWE.1/`, hay cần chỉnh link/gap nào?"
