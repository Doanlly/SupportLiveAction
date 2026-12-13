# ĐỒ THỊ DEPENDENCY (văn bản): [Phạm vi, ví dụ "LiveGuardian + LiveSessionLifecycle"]

**Đi kèm báo cáo:** LD_SWE1_Dependency_Report_[YYYYMMDD].md
**Chế độ:** DIAGRAM_MODE=text — đồ thị là **bảng cạnh + adjacency list + chuỗi + tầng**; không có ảnh, mermaid hay PlantUML. Mọi bảng dưới đây là kết quả nguyên văn của lệnh sau (không gõ tay):

```
py -3 -I tools/dep_scan.py graph --files [mọi file SRS output + file ngoài scope] --sections edges,adj,uc,files,chains,same,swe2
```

**Cách đọc:** "Dependent needs Source to have run first" — Scenario ở cột Dependent cần Source đã chạy trước. `[State]`/`[Data]`/`[Activation]`/`[Service]` là Type của link; `[NFR-…]` là ràng buộc phi chức năng (không tạo thứ tự xử lý). `cross-file` = nguồn ở file Function khác; `same-UC` = nguồn cùng UC (cần kiểm lại bằng phép thử sibling over-link).

**Khuyến nghị cho SWE.2 (thứ tự xử lý UC / Function):** [một dòng lấy từ "Recommended UC processing order"; nếu đồ thị mức file có vòng → ghi "không có thứ tự file hoàn chỉnh, xử lý theo thứ tự UC"]

---

## 1. Bảng cạnh (mức scenario) và NFR
[dán khối `### Edge table` — gồm bảng link scenario + bảng link NFR]

## 2. Adjacency list
[dán khối `### Adjacency lists` — "Depends-on" (scenario → nguồn cần) và "Used-by" (nguồn ← các scenario dùng nó, kèm số)]

## 3. Cạnh mức UC, tầng xử lý, thứ tự khuyến nghị
[dán khối `### UC-level edges` — cạnh UC tổng hợp (cạnh trong cùng UC bị SWE.2 bỏ qua), tầng 0..n, "Recommended UC processing order"]

## 4. Cạnh mức file (Function)
[dán khối `### File (Function) level edges and order` — kèm "File order" hoặc ghi chú vòng mức file]

## 5. Chuỗi phụ thuộc (Chain mapping)
[dán khối `### Chain mapping` — chuỗi dài nhất mỗi Feature, đọc trái → phải (trái chạy trước); ghi số chuỗi ngắn hơn đã lược]

Đồ thị lớn (> 30 scenario có link): tách một danh sách theo Feature + một bảng chỉ cạnh xuyên Feature (`--split feature`). Không liệt kê mọi tổ hợp chuỗi.

## 6. Link cùng UC cần kiểm lại (sibling over-link, V3)
[dán khối `### Same-UC links to re-verify`; mỗi dòng: xác nhận Given nằm **riêng** trong Then của nguồn, hay đổi đích]

## 7. Góc nhìn SWE.2 (mirror `get_dependency_graph.py`)
[dán khối `### SWE.2 view` — theo từng file: thứ tự UC, cạnh, vòng; cùng dòng "hypothetical merge" nếu các file được gộp vào một SRS]

> Công cụ SWE.2 nhận **một** file mỗi lần: chỉ thấy cạnh trong file đó, nên link chéo file chỉ thể hiện ở file này, không ở đầu ra của nó. Thứ tự xử lý chéo file lấy từ mục 3–4.

---

*(Chế độ DIAGRAM_MODE=puml là **ngủ đông**: chỉ bật khi chủ dự án ghi rõ trong tài liệu dự án; khi đó thêm một mô tả đồ thị dạng văn bản có thể dán vào công cụ vẽ bên ngoài. Mặc định không bao giờ tạo.)*
