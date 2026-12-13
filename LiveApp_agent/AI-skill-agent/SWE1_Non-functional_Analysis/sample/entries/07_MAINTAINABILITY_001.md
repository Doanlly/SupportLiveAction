| ID | LD_NFR_MAINTAINABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall keep the prohibited terms and mandatory phrases that the Guardian enforces in the versioned dictionary data, and all user-visible Guardian strings in string resources, with 0 hard-coded terms and 0 hard-coded user-visible literals in the Guardian source, measured by a static scan of the Guardian source. |
| Acceptance Criteria | 1. A scan of the Guardian source for the 9 seed rows of the sample dictionary (Appendix A) and the 4 sample mandatory phrases (Appendix B) shall find 0 occurrences outside test code and dictionary seed data.<br>2. A static analysis of the Guardian user-interface source shall report 0 hard-coded user-visible Vietnamese string literals. |
| Verification | Inspection |
| Source reference | NFR-MAINT-001: Từ điển, prompt tách khỏi code, có phiên bản; 100% chuỗi trong tài nguyên; đo: review kiến trúc<br>FR-SET-003: Mọi chuỗi PHẢI đặt trong file tài nguyên (MVP chỉ có tiếng Việt)<br>FR-DICT-001: Đồng bộ delta theo dict_version; APK đóng gói sẵn bản từ điển nền |
| Priority | Medium |

⚠️ Not yet confirmed (Q9): Acceptance Criteria 1 và 2 — phạm vi "chỉ mã và UI của Guardian" và cách quét tĩnh là giả định của agent (ASSUMPTION A-009); NFR-MAINT-001 nguồn nói "100% chuỗi trong tài nguyên" cho toàn app và đo bằng review kiến trúc.
