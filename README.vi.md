# demonssouls-nx-60

Bản tối ưu **Demon's Souls** cho Nintendo Switch đời đầu, làm trên bản port [liartes/demons-souls-nx](https://github.com/liartes/demons-souls-nx).

Người tối ưu: **Ninh Trần** · [English](README.md)

> Đây là mã nguồn để tham khảo, chưa phải bản cài sẵn. Chưa thử dựng lại từ kho này.

## Đã tối ưu và cải thiện

| Phần | Trước | Sau |
|---|---|---|
| Lúc chơi, fps thật / hiển thị | 30 / 30 | **29,8 / 59–60** |
| Phim, khung trễ mỗi 10 giây | 9–31 | **0–2** |

- **Rung HD:** rung theo từng cú đánh và theo tiếng động trong game, dùng cả hai motor ([hd-rumble-nx](https://github.com/galasat1/hd-rumble-nx)).
- Phim cắt cảnh phát được: gắn thẳng bộ giải mã, đổi màu bằng NEON.
- Rung HD chạy thật; bản gốc để trống hàm này.
- Vá chỗ rò bộ nhớ của deko3d.

Không ép xung. Bản port gốc đã chạy khoá 30 fps; phần CPU là công của tác giả gốc. Số đo trên một máy Switch V1, ở các cảnh đã ghi; chưa chơi trọn game.

fps hiển thị có tính khung do LSFG sinh ra. Độ trễ bấm nút vẫn theo fps thật.

## Trong kho có gì

- `src/`: script vá và mã viết thêm.

Đây là phần sửa thêm, không phải bản port đầy đủ. Bạn cần mã của [liartes/demons-souls-nx](https://github.com/liartes/demons-souls-nx), bản game của riêng mình và thư viện [lsfg-nx-x3](https://github.com/galasat1/lsfg-nx-x3). Script lấy từ máy phát triển nên phải sửa lại đường dẫn.

**Không có file game, NRO hay `Lossless.dll`.**

## Ghi công

- Bản port gốc: [liartes/demons-souls-nx](https://github.com/liartes/demons-souls-nx) (MIT). Đưa game lên Switch là công của họ.
- LSFG là công nghệ của Lossless Scaling (THS); nguồn mã xem ở lsfg-nx-x3.

## Giấy phép

Copyright (C) 2026 Ninh Trần, cho phần mã viết thêm. GPL-3.0-or-later. Phần của bản port gốc giữ giấy phép MIT.

## Bản quyền và miễn trừ trách nhiệm

- Phần mã do dự án này viết thuộc bản quyền của Ninh Trần. **Ai dùng lại phần mã này đều phải ghi danh "Ninh Trần" kèm link https://github.com/galasat1/demonssouls-nx-60**, giữ tệp [NOTICE](NOTICE) và tuân theo GPL-3.0 (điều khoản bổ sung theo mục 7b).
- Tên game, hình ảnh, âm thanh, nội dung và nhãn hiệu thuộc về chủ sở hữu tương ứng. Dự án không liên kết và không được bảo trợ bởi các hãng game, Nintendo hay Lossless Scaling.
- Kho này không cung cấp game và không ủng hộ vi phạm bản quyền. Chỉ dùng với bản game bạn sở hữu hợp pháp, và tự kiểm tra luật nơi bạn sống.
- Mã được cung cấp nguyên trạng, **không có bất kỳ bảo hành nào**. Chạy homebrew hoặc ép xung có thể gây treo máy, mất dữ liệu, hỏng máy hoặc bị khoá tài khoản. Bạn tự chịu rủi ro; trong phạm vi luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh.
- Nếu bạn là chủ bản quyền và thấy nội dung cần gỡ, hãy mở Issue để được xem xét.
