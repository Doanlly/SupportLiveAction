# SWE.3 PILOT: F05 TextMatcher (module `matcher`)

Mục tiêu: chạy trọn pipeline SWE.3 cho một Function để chủ dự án duyệt định dạng và chất lượng trước khi làm tiếp. Đã được chủ dự án đồng ý ngày 2026-12-24.

## Đọc trước
- `AI-skill-agent/SWE3_Software_Detailed_Design/CLAUDE.md`, `_COMMON/`, rồi `.claude/skills/pipeline-orchestrator/SKILL.md` và các worker skill cùng tài liệu tham chiếu của chúng; template `LD_SWE3_SDD_[Component_Name].md`.
- Đầu vào: `docs/SWE.1/LD_SWE1_TextMatcher_SRS.md`, `docs/SWE.2/LD_SWE2_SAD_TextMatcher.md`, `docs/SWE.2/_work/shared_ports.md` (các cổng của `matcher`), `docs/SWE.2/QA/TextMatcher_QA_Log.md`, `docs/SWE.2/QA/SharedPorts_QA_Log.md`.

## Đầu ra
- `docs/SWE.3/matcher/LD_SWE3_SDD_matcher.md` (tên theo quy ước của skill; nếu skill đòi tên khác thì theo skill), QA Log, báo cáo review DD và Code trong `docs/REVIEW/`.
- Code: `src/matcher/src/main/kotlin/app/livedirector/matcher/...`, test: `src/matcher/src/test/kotlin/...`, và `matcher_vectors.json` nếu SAD đòi (F05 là chủ, A-F05-203). Thêm `src/matcher/build.gradle.kts` tối thiểu theo SAD.

## Cách chạy
- Không tương tác: không hỏi người dùng. Mỗi checkpoint ⏸ của skill: chọn phương án khuyến nghị, ghi `A-nnn` vào QA Log, đi tiếp. Chủ dự án duyệt sau pilot.
- Không spawn agent con.
- Chạy validator của skill cho từng phase bằng `py -3 -B -I <script>`; báo kết quả thật.

## Build và test thật (không tải gì từ mạng)
- Trình biên dịch: `C:\Program Files\Android\Android Studio\plugins\Kotlin\kotlinc\bin\kotlinc.bat` (2.3.20); JDK: `java` trên PATH hoặc `...\Android Studio\jbr`.
- JUnit: `C:\Program Files\Android\Android Studio\lib\junit4.jar` (tìm thêm hamcrest-core trong cùng cây nếu cần).
- File build tạm (jar, class) để trong thư mục scratchpad của session, không để trong dự án.
- `matcher` phải biên dịch được mà không có Android SDK. Nếu SAD ép phụ thuộc Android thì báo, đừng lách.
- Viết test cho từng scenario MAIN/ALTERNATE/EDGE/EXCEPTION của SRS F05 ở mức module làm được; ghi rõ scenario nào không test được ở đây và vì sao.
- Đo thời gian khớp trên PC với từ điển giả lập (ví dụ 500 và 2000 mục, kịch bản 300 câu, chuỗi partial ngắn). Ghi là số đo trên PC bằng JVM, không phải trên điện thoại.

## Ràng buộc
- Chỉ văn bản: không `.puml/.png/.svg/mermaid`.
- Không bịa nội dung pháp lý hay từ điển thật; test dùng mục giả lập ghi rõ là giả lập.
- Không sửa `docs/SWE.1`, `docs/SWE.2`, bộ agent. Chỗ SAD sai hay không hiện thực được: ghi vào QA Log SWE.3 và báo cáo, đừng âm thầm đổi.
- Không đưa đường dẫn có tên người dùng hay email vào tài liệu hoặc code. Không commit, không gửi gì ra ngoài.

## Báo cáo cuối (ngắn)
File đã tạo; kết quả validator; kết quả biên dịch và test (số đạt/trượt, lỗi còn lại); số đo thời gian; chỗ SAD cần sửa; giả định chủ dự án nên xem.
