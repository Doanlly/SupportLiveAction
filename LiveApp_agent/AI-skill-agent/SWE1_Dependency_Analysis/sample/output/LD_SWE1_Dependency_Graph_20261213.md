# ĐỒ THỊ DEPENDENCY (văn bản): LiveGuardian + LiveSessionLifecycle

**Đi kèm báo cáo:** LD_SWE1_Dependency_Report_20261213.md
**Chế độ:** DIAGRAM_MODE=text — đồ thị là **bảng cạnh + adjacency list + chuỗi + tầng**; không có ảnh, mermaid hay PlantUML. Các bảng bên dưới là kết quả nguyên văn của lệnh:

```
py -3 -I tools/dep_scan.py graph --files sample/output/LD_SWE1_LiveGuardian_SRS.md sample/output/LD_SWE1_LiveSessionLifecycle_SRS.md --sections edges,adj,uc,files,chains,same,swe2
```

**Cách đọc:** "Dependent needs Source to have run first" — Scenario ở cột Dependent cần Source đã chạy trước. `[State]` là Type của link; `[NFR-…]` là ràng buộc phi chức năng (không tạo thứ tự xử lý). `cross-file` = nguồn ở file Function khác; `same-UC` = nguồn cùng UC (đã kiểm lại bằng phép thử sibling over-link ở mục 6).

**Khuyến nghị cho SWE.2 (thứ tự xử lý UC / Function):** xử lý theo thứ tự UC `LD_LivePrecheck_UC_001` (LiveSessionLifecycle) > `LD_GuardianAlert_UC_001` (LiveGuardian) > `LD_MandatoryPhrase_UC_001` (LiveGuardian) > `LD_LiveInterruption_UC_001` (LiveSessionLifecycle). Đồ thị mức file có vòng (LiveGuardian <-> LiveSessionLifecycle) nên **không có thứ tự file hoàn chỉnh** — hai Function phải được xử lý xen kẽ theo UC, mỗi file chỉ hoàn tất sau UC cuối của nó. Đồ thị mức UC không có vòng.

---

## 1. Bảng cạnh (mức scenario) và NFR
### Edge table (scenario level; read: Dependent needs Source to have run first)
| # | Dependent | Source | Type | Scope | Condition (Given atom) |
| --- | --- | --- | --- | --- | --- |
| 1 | LD_GuardianAlert_UC_001_SC_MAIN_001 | LD_LivePrecheck_UC_001_SC_MAIN_001 | State | cross-file | Session state = LIVE AND ASR is running and delivering partial/final… |
| 2 | LD_GuardianAlert_UC_001_SC_MAIN_002 | LD_LivePrecheck_UC_001_SC_MAIN_001 | State | cross-file | Session state = LIVE AND ASR is running and delivering partial/final… |
| 3 | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | LD_GuardianAlert_UC_001_SC_MAIN_001 | State | same-UC | an alert for the same term was shown less than 10 seconds ago |
| 4 | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | LD_LivePrecheck_UC_001_SC_MAIN_001 | State | cross-file | Session state = LIVE AND ASR is running and delivering partial/final… |
| 5 | LD_GuardianAlert_UC_001_SC_EDGE_001 | LD_LivePrecheck_UC_001_SC_MAIN_001 | State | cross-file | Session state = LIVE AND ASR is running and delivering partial/final… |
| 6 | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | LD_LivePrecheck_UC_001_SC_MAIN_001 | State | cross-file | Session state = LIVE AND ASR is running and delivering partial/final… |
| 7 | LD_MandatoryPhrase_UC_001_SC_MAIN_001 | LD_LivePrecheck_UC_001_SC_MAIN_001 | State | cross-file | Session state = LIVE AND ASR is running and delivering partial/final… |
| 8 | LD_LivePrecheck_UC_001_SC_ALTERNATE_002 | LD_LivePrecheck_UC_001_SC_ALTERNATE_001 | State | same-UC | the override confirmation dialog is displayed |
| 9 | LD_LiveInterruption_UC_001_SC_MAIN_001 | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | State | cross-file | Session state = FALLBACK AND Guardian state = Paused |

| # | Scenario | NFR | Type | Threshold / applicability |
| --- | --- | --- | --- | --- |
| 1 | LD_GuardianAlert_UC_001_SC_MAIN_001 | LD_NFR_PERFORMANCE_001 | NFR-Timing | partial result to alert display ≤ 300 ms (p95) |
| 2 | LD_GuardianAlert_UC_001_SC_MAIN_002 | LD_NFR_PERFORMANCE_001 | NFR-Timing | partial result to alert display ≤ 300 ms (p95) |
| 3 | LD_LivePrecheck_UC_001_SC_MAIN_001 | LD_NFR_PERFORMANCE_003 | NFR-Timing | ASR running ≤ 5 s after the user taps the start button |
| 4 | LD_LivePrecheck_UC_001_SC_ALTERNATE_002 | LD_NFR_PERFORMANCE_003 | NFR-Timing | ASR running ≤ 5 s after the user confirms the override |
| 5 | LD_LiveInterruption_UC_001_SC_MAIN_001 | LD_NFR_RELIABILITY_001 | NFR-Reliability | ASR restarts ≤ 2 s after the error or interruption ends |

## 2. Adjacency list
### Adjacency lists
Mode: single list (30 linked scenarios or fewer)

Depends-on (scenario -> sources it needs; Type in brackets):
- LD_GuardianAlert_UC_001_SC_MAIN_001 -> LD_LivePrecheck_UC_001_SC_MAIN_001 [State]; LD_NFR_PERFORMANCE_001 [NFR-Timing]
- LD_GuardianAlert_UC_001_SC_MAIN_002 -> LD_LivePrecheck_UC_001_SC_MAIN_001 [State]; LD_NFR_PERFORMANCE_001 [NFR-Timing]
- LD_GuardianAlert_UC_001_SC_ALTERNATE_001 -> LD_GuardianAlert_UC_001_SC_MAIN_001 [State]; LD_LivePrecheck_UC_001_SC_MAIN_001 [State]
- LD_GuardianAlert_UC_001_SC_EDGE_001 -> LD_LivePrecheck_UC_001_SC_MAIN_001 [State]
- LD_GuardianAlert_UC_001_SC_EXCEPTION_001 -> LD_LivePrecheck_UC_001_SC_MAIN_001 [State]
- LD_MandatoryPhrase_UC_001_SC_MAIN_001 -> LD_LivePrecheck_UC_001_SC_MAIN_001 [State]
- LD_LivePrecheck_UC_001_SC_MAIN_001 -> LD_NFR_PERFORMANCE_003 [NFR-Timing]
- LD_LivePrecheck_UC_001_SC_ALTERNATE_002 -> LD_LivePrecheck_UC_001_SC_ALTERNATE_001 [State]; LD_NFR_PERFORMANCE_003 [NFR-Timing]
- LD_LiveInterruption_UC_001_SC_MAIN_001 -> LD_GuardianAlert_UC_001_SC_EXCEPTION_001 [State]; LD_NFR_RELIABILITY_001 [NFR-Reliability]

Used-by (source <- dependents, with counts):
- LD_LivePrecheck_UC_001_SC_MAIN_001 <- (6) LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_MAIN_002, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_EDGE_001, LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_MandatoryPhrase_UC_001_SC_MAIN_001
- LD_NFR_PERFORMANCE_001 <- (2) LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_MAIN_002
- LD_NFR_PERFORMANCE_003 <- (2) LD_LivePrecheck_UC_001_SC_MAIN_001, LD_LivePrecheck_UC_001_SC_ALTERNATE_002
- LD_GuardianAlert_UC_001_SC_EXCEPTION_001 <- (1) LD_LiveInterruption_UC_001_SC_MAIN_001
- LD_GuardianAlert_UC_001_SC_MAIN_001 <- (1) LD_GuardianAlert_UC_001_SC_ALTERNATE_001
- LD_LivePrecheck_UC_001_SC_ALTERNATE_001 <- (1) LD_LivePrecheck_UC_001_SC_ALTERNATE_002
- LD_NFR_RELIABILITY_001 <- (1) LD_LiveInterruption_UC_001_SC_MAIN_001

## 3. Cạnh mức UC, tầng xử lý, thứ tự khuyến nghị
### UC-level edges and layers (what SWE.2 aggregates; same-UC links are ignored there)
| # | UC (dependent) | UC (source) | Scenario links | File (dep.) | File (src.) |
| --- | --- | --- | --- | --- | --- |
| 1 | LD_GuardianAlert_UC_001 | LD_LivePrecheck_UC_001 | 5 | LD_SWE1_LiveGuardian_SRS.md | LD_SWE1_LiveSessionLifecycle_SRS.md |
| 2 | LD_MandatoryPhrase_UC_001 | LD_LivePrecheck_UC_001 | 1 | LD_SWE1_LiveGuardian_SRS.md | LD_SWE1_LiveSessionLifecycle_SRS.md |
| 3 | LD_LiveInterruption_UC_001 | LD_GuardianAlert_UC_001 | 1 | LD_SWE1_LiveSessionLifecycle_SRS.md | LD_SWE1_LiveGuardian_SRS.md |

Layers (level 0 = no dependency; process lower levels first; ties keep document order):
| Level | UC ids |
| --- | --- |
| 0 | LD_LivePrecheck_UC_001 |
| 1 | LD_GuardianAlert_UC_001, LD_MandatoryPhrase_UC_001 |
| 2 | LD_LiveInterruption_UC_001 |

Recommended UC processing order: LD_LivePrecheck_UC_001 [LiveSessionLifecycle] > LD_GuardianAlert_UC_001 [LiveGuardian] > LD_MandatoryPhrase_UC_001 [LiveGuardian] > LD_LiveInterruption_UC_001 [LiveSessionLifecycle]

## 4. Cạnh mức file (Function)
### File (Function) level edges and order
| # | File (dependent) | File (source) | UC-level links |
| --- | --- | --- | --- |
| 1 | LD_SWE1_LiveGuardian_SRS.md | LD_SWE1_LiveSessionLifecycle_SRS.md | 6 |
| 2 | LD_SWE1_LiveSessionLifecycle_SRS.md | LD_SWE1_LiveGuardian_SRS.md | 1 |

File order: none. The aggregated file graph has a cycle, so neither Function can be finished as a whole before the other; follow the UC order above (the Function of each UC is shown in brackets).

## 5. Chuỗi phụ thuộc (Chain mapping)
### Chain mapping (longest chain per Feature; read left to right: the left side runs first)
| # | Feature of last scenario | Length | Chain |
| --- | --- | --- | --- |
| 1 | GuardianAlert | 3 | LD_LivePrecheck_UC_001_SC_MAIN_001 -> LD_GuardianAlert_UC_001_SC_MAIN_001 -> LD_GuardianAlert_UC_001_SC_ALTERNATE_001 |
| 2 | MandatoryPhrase | 2 | LD_LivePrecheck_UC_001_SC_MAIN_001 -> LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| 3 | LivePrecheck | 2 | LD_LivePrecheck_UC_001_SC_ALTERNATE_001 -> LD_LivePrecheck_UC_001_SC_ALTERNATE_002 |
| 4 | LiveInterruption | 3 | LD_LivePrecheck_UC_001_SC_MAIN_001 -> LD_GuardianAlert_UC_001_SC_EXCEPTION_001 -> LD_LiveInterruption_UC_001_SC_MAIN_001 |

2 shorter chain(s) not shown (they end at other sinks of the same Feature).

## 6. Link cùng UC cần kiểm lại (sibling over-link, V3)
### Same-UC links to re-verify (sibling over-link test, V3)
| Dependent | Source | Type | Condition |
| --- | --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | LD_GuardianAlert_UC_001_SC_MAIN_001 | State | an alert for the same term was shown less than 10 seconds ago |
| LD_LivePrecheck_UC_001_SC_ALTERNATE_002 | LD_LivePrecheck_UC_001_SC_ALTERNATE_001 | State | the override confirmation dialog is displayed |

Kết quả kiểm lại: (1) `LD_GuardianAlert_UC_001_SC_ALTERNATE_001` -> `…_MAIN_001`: Given "an alert for the same term was shown less than 10 seconds ago" nằm **riêng** trong Output của MAIN_001 (cảnh báo đã hiển thị, đặt mốc thời gian) — giữ. (2) `LD_LivePrecheck_UC_001_SC_ALTERNATE_002` -> `…_ALTERNATE_001`: Given "the override confirmation dialog is displayed" do ALTERNATE_001 mở hộp thoại — giữ; link pre-filled cũ tới `…_MAIN_001` đã bị loại (chỉ chung tiền điều kiện PreCheck).

## 7. Góc nhìn SWE.2 (mirror get_dependency_graph.py)
### SWE.2 view (mirror of get_dependency_graph.py: per file; Dependency field + MAIN state match)
- LD_SWE1_LiveGuardian_SRS.md: UC order = LD_GuardianAlert_UC_001 > LD_MandatoryPhrase_UC_001; edges = none; cycles = 0
- LD_SWE1_LiveSessionLifecycle_SRS.md: UC order = LD_LivePrecheck_UC_001 > LD_LiveInterruption_UC_001; edges = none; cycles = 0
- ALL FILES (hypothetical merge): UC order = LD_LivePrecheck_UC_001 > LD_MandatoryPhrase_UC_001 > LD_GuardianAlert_UC_001 > LD_LiveInterruption_UC_001; edges = LD_GuardianAlert_UC_001 -> LD_LivePrecheck_UC_001 [state session state = live]; LD_GuardianAlert_UC_001 -> LD_LiveInterruption_UC_001 [state session state = live]; LD_GuardianAlert_UC_001 -> LD_LivePrecheck_UC_001 [Dependency field]; LD_MandatoryPhrase_UC_001 -> LD_LivePrecheck_UC_001 [Dependency field]; LD_LiveInterruption_UC_001 -> LD_GuardianAlert_UC_001 [Dependency field]; cycles = 1

Công cụ SWE.2 nhận **một** file mỗi lần: chỉ thấy cạnh trong file đó, nên link chéo file không xuất hiện ở đầu ra của nó (từng file: `edges = none`). Dòng "hypothetical merge" mô phỏng khi các file được gộp vào một SRS: công cụ SWE.2 còn thêm cạnh suy luận từ `Input State`/`Output State` của scenario MAIN và báo vòng LiveGuardian <-> LiveInterruption (xem `A-008`): nguyên nhân là `Session state = LIVE` vừa là Input của Guardian vừa là Output của Resume Live; vòng này không có ở mức link Dependency và không xảy ra khi mỗi file chạy riêng.
