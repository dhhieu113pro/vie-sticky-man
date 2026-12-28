# Vie Sticky Man

Dựng hoạt hình người que từ kịch bản JSON và xuất MP4 ngay trên máy. Bản dựng chính dùng máy diễn gốc để giữ chuyển động, góc máy, bối cảnh, phụ đề theo từng từ và ảnh bìa. Lần chạy có lời thoại đầu tiên sẽ tải mô hình VieNeu.

## Chạy trong WSL

Mở thư mục này trong WSL với Python 3.12 và phông chữ Noto Sans, DejaVu Sans hoặc một phông TrueType hỗ trợ tiếng Việt.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium-headless-shell
python render_original.py examples/chiec-o-original.json out/chiec-o-goc
```

`render_original.py` tìm máy diễn ở thư mục `../video`. Dùng `--engine /path/to/video` nếu checkout nằm ở nơi khác. `branding.py` và `vie_badge.js` gắn tên và huy hiệu Vie vào bản JavaScript tạm dùng để dựng, gồm phần mở đầu, màn kết và ảnh bìa. Khi cần dùng nhạc có sẵn trên máy, truyền `--music-dir /path/to/audio` và đặt `nhac` thành tên tệp bỏ phần mở rộng.

## Bản dựng thử với thư viện nhân vật riêng

```sh
python render.py examples/chiec-o.json out/chiec-o.mp4
```

Dùng `--silent` để thử hình nhanh, `--width 1080` để xuất 1080 × 1920, hoặc `--font /path/to/font.ttf` để chọn phông. Mặc định xuất 720 × 1280 ở 24 fps.

## Kịch bản

Mỗi cảnh có tên bối cảnh (`setting`), bảng màu (`theme`), tối đa hai người trên màn hình (`cast`), và các câu thoại (`lines`). `voices` ánh xạ tên nhân vật tới tên giọng VieNeu. Một người nói ngoài khung có thể có lời thoại mà không cần có mặt trong `cast`. Các bảng màu hiện có là `rain`, `warm`, và `day`.

## Chọn tạo hình

Thêm trường `designs` để gán tên nhân vật trong `cast` cho một mã mẫu. Tạo hình gồm trang phục, kiểu tóc, phụ kiện và chuyển động tay, miệng khi nói. Các vai không có mã vẫn dùng tạo hình người que cơ bản.

```json
{
  "designs": {
    "Nam": "hoc-sinh",
    "Tuấn": "ban-di-mua"
  }
}
```

Xuất bảng xem trước của toàn bộ 12 mẫu, kèm mã dùng trong kịch bản.

```sh
python characters.py out/thu-vien-nhan-vat.png
```
