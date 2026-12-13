# Q&A Log — SWE.1 (LD)
**Created:** 2026-12-13 · **Last updated:** 2026-12-13

> MẪU MINH HỌA: chỉ gồm các mục phát sinh khi viết `LD_SWE1_LiveGuardian_SRS.md` (mẫu cùng thư mục). Trong SRS, nhãn `Qn` là số thứ tự cục bộ của ghi chú `⚠️ Not yet confirmed`; cột `Where` dưới đây cho biết scenario tương ứng.

## Assumptions
| ID | Function | Where (scenario/section) | Assumption | Rationale | Rejected alternatives | Impact | Status |
|---|---|---|---|---|---|---|---|
| A-001 | LiveGuardian | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 AC1, AC3 (Q-beh-01) | Chuyển sang FALLBACK trong ≤1 giây sau lỗi ASR thứ 3 trong 60 giây; banner gợi ý hiện trong ≤1 giây sau khi chuyển | FR-LIVE-004/§5.2 chỉ nêu ngưỡng "≥3 lỗi/60 giây", không nêu thời gian phản ứng | 2 giây (chậm, người bán nói tiếp không được nhắc); 300 ms (quá chặt cho việc đổi chế độ) | Độ chính xác của test; không đổi hành vi | Open |
| A-002 | LiveGuardian | LD_MandatoryPhrase_UC_001_SC_MAIN_001 AC1, AC2 (Q-beh-02) | Thẻ nhắc xanh dương hiện trong ≤1 giây sau khi đến mốc lặp | FR-LIVE-007/FR-TML-003 không nêu độ trễ hiện thẻ | Dùng 300 ms của NFR-PERF-001 (chỉ áp dụng cho cảnh báo từ cấm, không cho nhắc) | Độ chính xác của test | Open |
| A-003 | LiveGuardian | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 When (Q-spec-01) | "Đổi sang sản phẩm TPBVSK" là một mốc của timeline phát sự kiện cho Guardian (không phải thao tác thủ công riêng trong Live Mode) | FR-LIVE-007/FR-TML-003 nhắc "mỗi lần đổi sản phẩm" nhưng không nêu ai/bước nào thực hiện | Thao tác người dùng trên S10 (không có màn/nút tương ứng trong nguồn) | Có thể phải thêm UC của Timeline; đổi trigger của ALTERNATE_001 | Open |
| A-004 | LiveGuardian | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 AC1, AC2 (Q-beh-02) | Đánh dấu ✓ và đổi trạng thái sang Said trong ≤1 giây sau khi nhận kết quả ASR khớp ≥80% | FR-LIVE-007 không nêu độ trễ đánh dấu; dùng cùng ngưỡng A-002 | 300 ms | Độ chính xác của test | Open |
| A-005 | LiveGuardian | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 Then/Output State (Q-spec-02) | Khi ASR lỗi ≥3/60 s, phiên tự chuyển sang FALLBACK và hiện banner gợi ý (không chờ người dùng xác nhận) | §5.2 ghi nhãn "ASR lỗi ≥3/60s hoặc người dùng chọn" cho LIVE → FALLBACK; FR-LIVE-004 chỉ nói "tự đề xuất" | Chỉ hiện gợi ý, chờ người dùng bấm mới chuyển (khớp "đề xuất" nhưng không khớp nhãn §5.2) | Đổi Output State của EXCEPTION_001 | Open |

## Questions
| ID | Function | Where | Question | Basis | Proposed answer | Status | Answer / Change note |
|---|---|---|---|---|---|---|---|
| Q-beh-01 | LiveGuardian | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | Thời gian tối đa từ lỗi ASR thứ 3 đến khi vào FALLBACK và hiện banner? | FR-LIVE-004, §5.2 | 1 giây (A-001) | Open | — |
| Q-beh-02 | LiveGuardian | LD_MandatoryPhrase_UC_001_SC_MAIN_001, SC_ALTERNATE_002 | Độ trễ tối đa hiện thẻ nhắc và đánh dấu ✓? | FR-LIVE-007, FR-TML-003 | 1 giây (A-002, A-004) | Open | — |
| Q-spec-01 | LiveGuardian | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 | Việc "đổi sản phẩm" trong phiên live do thành phần nào phát sự kiện (timeline hay thao tác người dùng)? | FR-LIVE-007, FR-TML-003 | Timeline phát sự kiện (A-003) | Open | — |
| Q-spec-02 | LiveGuardian | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | "Tự đề xuất fallback" là chuyển tự động kèm gợi ý, hay chỉ gợi ý chờ xác nhận? | FR-LIVE-004, §5.2 | Chuyển tự động kèm gợi ý (A-005) | Open | — |
| Q-prod-01 | LiveGuardian | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | Ai biên tập từ điển hằng tuần và chốt mức severity của từng cụm (vd "tốt nhất" = 2)? | SRS nguồn Phụ lục A, Phụ lục D mục 4 | AI tìm kiếm và phân tích; mỗi mục có nguồn trích dẫn | ✅ Answered | Chủ dự án chọn AI làm việc này (PD-04, 2026-12-13); severity do AI đề xuất kèm nguồn trích dẫn (FR-ADM-002); bước "reviewed" do checklist DICTIONARY_RULES thực hiện |
| Q-prod-02 | LiveGuardian | LD_MandatoryPhrase_UC_001_SC_MAIN_001 | Câu của ngành khác ngoài TPBVSK (vd mỹ phẩm — "khuyến nghị") có được nhắc như câu bắt buộc trong MVP không? | SRS nguồn Phụ lục B | Chỉ nhắc câu TPBVSK (BR-008) trong MVP | ⏭ T.B.D | — |

---
Tổng kết phiên: Q&A Log — 11 mục ghi trong phiên (A: 5, Q-spec: 2, Q-beh: 2, Q-prod: 2; 4 câu hỏi Q-spec/Q-beh gắn với 5 A-nnn) → docs/SWE.1/QA/LD_SWE1_QA_Log.md
