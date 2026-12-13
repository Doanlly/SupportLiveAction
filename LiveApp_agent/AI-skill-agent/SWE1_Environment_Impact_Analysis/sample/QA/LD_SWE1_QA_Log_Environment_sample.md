# Q&A Log — SWE.1 (LD) — mẫu cho skill environment-impact-analyzer
**Created:** 2026-12-13 · **Last updated:** 2026-12-13

Mẫu này minh họa các mục skill ghi khi phân tích Section 5 của Function LiveGuardian. Đánh số tiếp theo QA Log của bước viết SRS (A-001 và A-002 đã dùng trong `sample/input/LD_SWE1_LiveGuardian_SRS.md`); `Q3..Q6` là số `⚠️ Not yet confirmed` trong SRS (Q1, Q2 đã dùng). Trong dự án thật, ghi vào `docs/SWE.1/QA/LD_SWE1_QA_Log.md` và lấy số kế tiếp từ file đó.

## Assumptions
| ID | Function | Where (scenario/section) | Assumption | Rationale | Rejected alternatives | Impact | Status |
|---|---|---|---|---|---|---|---|
| A-003 | LiveGuardian | §5.1.1 Vibration Motor, Risk (Q3) | Nhiễu do rung chỉ được nêu khi micro tích hợp là nguồn vào đang chọn | SRS nguồn §6 cho chọn micro ngoài (có dây/BT) nên rủi ro phụ thuộc nguồn vào; micro tích hợp là mặc định hợp lý | Nêu rủi ro vô điều kiện; bỏ hẳn rủi ro | Chỉ đổi câu Risk; không đổi Severity (Usage luôn Low) | Open |
| A-004 | LiveGuardian | §5.1.2 CPU (SoC compute) (Q4) | Ngân sách 300 ms (NFR-PERF-001, AC-LIVE-006) quy cho tài nguyên CPU, loại Constraint C1, Severity High | Nguồn nêu ngân sách thời gian thực nhưng không nêu tài nguyên chịu ràng buộc; CPU dùng chung với ASR/render là tài nguyên gần nhất | Không ghi CPU (để toàn bộ cho NFR mục 4); gắn vào "scheduling" (không có trong bảng tra) | Nếu bỏ bảng này thì mất liên kết NFR-PERF-001 → môi trường cho SWE.2 | Open |
| A-005 | LiveGuardian | §5.4.1 RAM (Q5) | Trạng thái ghi nhận câu bắt buộc trong cửa sổ 15 phút chỉ nằm trong RAM, không lưu xuống đĩa | FR-LIVE-015 liệt kê checkpoint gồm vị trí câu, thời gian, bộ đếm vi phạm — không gồm trạng thái câu bắt buộc | Lưu trạng thái này vào Room mỗi checkpoint | Sau crash và "Tiếp tục phiên", cửa sổ 15 phút bắt đầu lại (xem Q-des-01) | Open |
| A-006 | LiveGuardian | §5.4.4 Internal storage (Q6) | Log kỹ thuật (số lỗi ASR khi chuyển FALLBACK) lưu trong tệp riêng của app | SRS nguồn §7.2 chỉ nêu "log kỹ thuật 30 ngày", không nêu nơi lưu | Bảng Room `technical_log` (SRS §7.1 không có bảng này) | SWE.2 có thể đổi Resource sang Room mà không đổi nội dung scenario | Open |

## Questions
| ID | Function | Where | Question | Basis | Proposed answer | Status | Answer / Change note |
|---|---|---|---|---|---|---|---|
| Q-spec-01 | LiveGuardian | SRS nguồn §7.2 | Log kỹ thuật lưu ở đâu và định dạng nào? | §7.2: "Log kỹ thuật 30 ngày" | Tệp riêng của app, xoay vòng 30 ngày (A-006) | Open | — |
| Q-beh-01 | LiveGuardian | §5.1.1 | Xung rung 200 ms làm nhiễu micro tích hợp tới mức nào trên 5 thiết bị tham chiếu? | Chưa có số liệu; cần đo | Đo ở POC tuần 1–2; nếu ảnh hưởng ASR thì SWE.2 xem xét trì hoãn xung hoặc tắt rung khi dùng micro tích hợp | Open | — |
| Q-des-01 | LiveGuardian / LiveSessionLifecycle | A-005 | Có đưa trạng thái câu bắt buộc vào checkpoint 5 giây (FR-LIVE-015) để cửa sổ 15 phút sống sót sau crash không? | FR-LIVE-015, FR-LIVE-007 | Có, thêm một cột trạng thái vào checkpoint (chi phí ghi rất nhỏ) | Open | — |

(Không có `Q-prod`: phân tích môi trường của function này không phát sinh quyết định sản phẩm.)

## Environment analysis log (quyết định theo scenario; mục "no-impact" và "owned elsewhere")
| Scenario / Behavior | Quyết định | Quy tắc | Ghi chú |
|---|---|---|---|
| Mọi scenario — Microphone đang hoạt động (Input Data) | Owned elsewhere → LiveSessionLifecycle | STEP 2e | Foreground Service (microphone) và Microphone không ghi lặp ở LiveGuardian (2.2 Out of Scope) |
| GA_SC_MAIN_001/002, EXCEPTION_001, MP_SC_MAIN_001 — banner, viền, thẻ nhắc | Không impact | STEP 2d | UI của chính app; nhấp nháy ≤3 lần/giây là hành vi UI |
| GA_SC_MAIN_002 — "shall not vibrate" | Không impact | STEP 2f | Phủ định thuần, không phải luật cứng |
| GA_SC_EXCEPTION_001 — Pause Guardian | Không impact | STEP 2g | Đổi trạng thái, không giữ tập dữ liệu |
| 5.2 Operating System, 5.3 Communication | `No impact identified.` | STEP 5e | Guardian chạy offline trong FGS của function khác |
| `--exempt` | Rỗng | STEP 5f | 6/6 scenario đã được phủ bởi ít nhất một bảng |

Tổng kết: Q&A Log — 7 mục ghi trong phiên (A: 4, Q-spec: 1, Q-beh: 1, Q-des: 1, Q-prod: 0) → `sample/QA/LD_SWE1_QA_Log_Environment_sample.md`.
