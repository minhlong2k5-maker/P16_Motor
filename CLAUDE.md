# P16_Motor — thiết kế lại cho khách (trước đó: review thuê)
Mạch của khách: bộ điều khiển động cơ DC 2 vòng dòng–tốc độ, STM32F103C8T6, Rev 2.2 (NHOM 01). KHÔNG phải mạch của mình.

## Phạm vi MỚI (04/12): thiết kế lại Rev 3 — đợt 1 chỉ schematic
- Kế hoạch + quyết định K1–K7: `docs/SCH_PLAN.md`; đề bài `docs/brief/Yeu_cau_de_tai_P16.txt`.
- Áp quy tắc IMU: `~/.claude/skills/altium-eda-agent-playbook/SCH_STYLE.md`, `docs/project/DESIGN_RULES.md` (chỉ 2 file này của IMU); gom mã BOM.
- Project Altium mới ở `design/` (không đụng `work/`, `source/`). Quyền ghi MCP: user tự chạy `scripts/switch_mcp_write.ps1` khi tới bước vẽ.

## Phạm vi cũ — review (đã xong lượt 1, giữ để tham khảo)
- Chỉ **chỉ lỗi** schematic + PCB, KHÔNG sửa file hộ (sửa hộ = phí riêng).
- 2 lượt: lượt 1 soát toàn bộ; lượt 2 chỉ re-check lỗi lượt 1 + xem nhanh Gerber/BOM.
- Đầu ra: `docs/REVIEW.md` → PDF/docx, 3 mức lỗi, mỗi lỗi mức 1–2 có 1 câu sửa cụ thể + ảnh khoanh đỏ.

## Quy tắc
- Đọc `docs/STATUS.md` trước; đề bài/điều khoản ở `docs/BRIEF.md`.
- `source/` = bản gốc khách gửi — CẤM sửa/mở bằng Altium. Mọi thao tác Altium chạy trên `work/`.
- (Review) MCP read-only cho `work/`.
- Checklist: `common/checklists/REVIEW_CHECKLIST.md` (phần chung + phần động cơ).
- KHÔNG tin báo cáo ERC/DRC/BOM/mô phỏng kèm theo của khách: tự chạy lại ERC/DRC, tra mẫu ≥10 mã BOM.
- Không đọc docs IMU_Breath khác ngoài 2 file quy tắc nêu trên.
- Datasheet của job này để ở `datasheets/`; output thô vào `reports/`, chỉ đọc bản đã lọc.
