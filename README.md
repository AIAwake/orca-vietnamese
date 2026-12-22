# Orca — Tiếng Việt (Vietnamese language pack)

Community Vietnamese (`vi`) interface language pack for [Orca](https://github.com/stablyai/orca).
Gói ngôn ngữ tiếng Việt (cộng đồng) cho giao diện Orca.

## English

- Covers the interface strings of Orca 1.4.318 (24,006 of the 24,007 keys found in the app; 30,103 entries in total, including plural forms and older keys): settings, sidebars, editor,
  terminal, source control, integrations, onboarding, dashboard and menus.
- Untranslated or newer strings fall back to Orca's English automatically.
- Orca always shows its own English text for a small set of security-sensitive dialogs
  (plugin install/update, delete-workspace confirmations, account data, and similar). A language
  pack cannot translate those; this is an Orca design rule, not a gap in the pack.
- Requires Orca `>=1.4.246`. Data-only plugin: no code, no network, no permissions.

### Install

1. In a terminal: `orca plugin catalog add AIAwake/orca-vietnamese` (approve the printed fingerprint), then
   `orca plugin install aiawake.vietnamese`. Installed this way the pack updates itself while Orca's
   plugin auto-update is on (a new version shows up about 12 h after it is published).
2. Settings → Appearance → Language → **Tiếng Việt**.

### Contributing

Fix wording by opening a pull request against `locales/vi.json`. Keep the key structure and
every `{{placeholder}}` unchanged. Brand names and common developer terms (branch, commit,
worktree, pull request) stay in English.

## Tiếng Việt

- Phủ chuỗi giao diện của Orca 1.4.318 (24.006 / 24.007 khóa tìm thấy trong ứng dụng; tổng 30.103 mục, gồm cả dạng số nhiều và khóa cũ): cài đặt, thanh bên, trình soạn thảo,
  terminal, quản lý mã nguồn, tích hợp, hướng dẫn ban đầu, bảng điều khiển và menu.
- Chuỗi chưa dịch hoặc mới hơn sẽ tự hiện tiếng Anh của Orca.
- Một số hộp thoại liên quan bảo mật (cài/cập nhật plugin, xác nhận xoá workspace, dữ liệu tài khoản…)
  luôn hiện tiếng Anh do Orca quy định; gói ngôn ngữ không dịch được các câu này.
- Cần Orca `>=1.4.246`. Plugin chỉ chứa dữ liệu: không có mã chạy, không mạng, không xin quyền.

### Cài đặt

1. Trong terminal: `orca plugin catalog add AIAwake/orca-vietnamese` (duyệt mã xác nhận được in ra), rồi
   `orca plugin install aiawake.vietnamese`. Cài theo cách này, gói tự cập nhật khi Orca bật tự cập nhật plugin
   (bản mới xuất hiện sau khoảng 12 giờ kể từ lúc đăng).
2. Settings → Appearance → Language → **Tiếng Việt**.

### Đóng góp

Sửa câu chữ bằng pull request vào `locales/vi.json`. Giữ nguyên cấu trúc khoá và mọi `{{placeholder}}`.
Tên thương hiệu và thuật ngữ lập trình phổ biến (branch, commit, worktree, pull request) để tiếng Anh.

## License

MIT

## Acknowledgements / Ghi nhận

Some strings were adapted from [Miinwan/orca-vietnamese](https://github.com/Miinwan/orca-vietnamese) (MIT); see `THIRD_PARTY_NOTICES.md`.
Một số chuỗi được điều chỉnh từ gói của Miinwan (MIT).
