# SWE1_Requirements_Analysis

Agent viết **SWE.1 SRS** (Use Case → Scenario Given/When/Then, text-only) cho ứng dụng Trợ lý Đạo diễn Livestream từ SRS nguồn v1.0 (ISO 29148).

## Bắt đầu nhanh (trong Claude Code, mở thư mục này)
```
/swe1-intake                      # 1 lần: inventory ID, chốt Function Registry
/swe1-write-srs TextMatcher       # pilot 1
/swe1-write-srs LiveGuardian      # pilot 2 (xem sample/ để biết chuẩn)
/swe1-review LiveGuardian
```
Kiểm thủ công:
```
py -3 -I tools/check_srs.py sample/LD_SWE1_LiveGuardian_SRS.md
py -3 -I tools/build_traceability.py inventory --source "<SRS nguồn>.md" --out ../../docs/SWE.1/_work/source_inventory.md
```

## Vai trò và nguồn gốc
Agent này **điều phối**: intake (inventory ID nguồn, chốt Function Registry), review và kiểm phủ toàn cục; các công cụ `build_traceability.py`, `check_srs.py`, `update_toc.py` do tôi viết mới. Bốn skill chuyên biệt chuyển thể từ repo công ty (đã bỏ dữ liệu ô tô) nằm ở thư mục anh em: `SWE1_Functional_Analysis`, `SWE1_Non-functional_Analysis`, `SWE1_Environment_Impact_Analysis`, `SWE1_Dependency_Analysis`. Mẫu `sample/LD_SWE1_LiveGuardian_SRS.md` là bản mini sớm; ví dụ đầy đủ theo quy tắc Functional nằm ở `../SWE1_Functional_Analysis/sample/` (ở đó cảnh báo severity 2 là ALTERNATE, không phải MAIN).

Xem `CLAUDE.md` để biết quy tắc cứng và danh sách file.
