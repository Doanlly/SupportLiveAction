# SWE1_Non-functional_Analysis

Skill viết **mục 4 "Non-functional Requirements"** (4.1–4.6) của SWE.1 SRS cho **một Function** của ứng dụng Trợ lý Đạo diễn Livestream (LD), từ **SRS nguồn v1.0** (§8 NFR-xxx, C-1..C-4, BR, AC, KPI BG) và sự thật nền tảng Android. Không có tài liệu khách hàng; đầu ra chỉ văn bản/bảng.

## Bắt đầu nhanh (mở Claude Code trong thư mục này)

```
/swe1-nfr LiveGuardian          # 5 bước có duyệt: scope → phân loại → đối chiếu → soạn → ghi
```
Kiểm thủ công trên mẫu:
```
py -3 -I tools/write_nfr_entry.py --mode check-fragment --file sample/LD_SWE1_LiveGuardian_NFR.md --srs ../SWE1_Requirements_Analysis/sample/LD_SWE1_LiveGuardian_SRS.md --qa-log sample/LD_SWE1_NFR_QA_Log_sample.md
py -3 -I ../SWE1_Requirements_Analysis/tools/check_srs.py sample/LD_SWE1_LiveGuardian_SRS_merged.md
```

## 5 bước (giữ từ skill gốc)

| Bước | File | Kết quả |
|---|---|---|
| 1 | `steps/step1-extract-function-scope.md` | Owned/Dependency Keywords của Function (theo registry của umbrella) |
| 2 | `steps/step2-classify-reference-items.md` | Bảng phân loại Related / Not Related / Uncertain cho 17 NFR + C/BR/AC/KPI |
| 3 | `steps/step3-reconcile-sources.md` | Gộp theo khái niệm đo lường, thứ bậc nguồn, kiểm Android, tự đặt số (ASSUMPTION) |
| 4 | `steps/step4-draft-requirement.md` | 9 hàng `ID → Priority` + dòng `⚠️ Not yet confirmed (Qn)` |
| 5 | `steps/step5-map-output.md` | `tools/write_nfr_entry.py` → fragment `output/LD_SWE1_<Function>_NFR.md` → chèn vào SRS |

Sau mỗi bước skill dừng, trình bày kết quả + phương án khuyến nghị và chờ duyệt.

## Cấu trúc

```
SKILL.md · CLAUDE.md · TEXT_PLAYBOOK.txt · ADAPTATION_REPORT.md · CHANGELOG.md
steps/            5 file quy tắc từng bước
tools/write_nfr_entry.py   init-output · append-entry · set-no-requirement · add-note · check-fragment · next-ids · merge-into-srs
input/            .gitkeep + non_functional_template.md (khung fragment, không bao giờ sửa)
output/           fragment đang làm (git bỏ qua)
sample/           ví dụ LiveGuardian: entries/, fragment, SRS đã chèn, QA Log mẫu, worksheet 5 bước, EVIDENCE.md
.claude/commands/swe1-nfr.md   lệnh /swe1-nfr
_COMMON/          bản sao 3 file quy tắc chung (profile, text-only, adaptation map)
```

Quy tắc cứng, đường dẫn I/O và tương thích với agent umbrella: xem `CLAUDE.md`. Ghi chú về những gì đã đổi so với skill gốc: `ADAPTATION_REPORT.md`.
