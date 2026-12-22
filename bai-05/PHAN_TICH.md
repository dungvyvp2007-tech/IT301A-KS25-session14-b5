# Phân tích và thiết kế: tài khoản cảnh báo VietinBank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Kiểm tra giao dịch | `account_text: str`, `amount_text: str` | `"CHẶN: tài khoản <số> nằm trong danh sách cảnh báo"` hoặc `"Cho phép chuyển <tiền>đ tới <số>"` | STK chứa khoảng trắng/dấu gạch vẫn khớp nhờ chuẩn hoá (Bẫy 1); STK sai dạng/rỗng → `"Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số"`; tiền < 10.000, âm, thập phân, chữ, rỗng → `"Lỗi: Số tiền phải là số nguyên từ 10000 trở lên"` (Bẫy 2) |
| 2. Thêm tài khoản cảnh báo | `account_text: str` | `"Đã thêm <số>. Danh sách có <k> tài khoản."` | STK sai → `"Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số"`; thêm trùng (kể cả viết khác kiểu) → `"Lỗi: Tài khoản đã có trong danh sách cảnh báo"` (Bẫy 3) |
| 3. Kiểm tra một lô tài khoản | `batch_text: str` (các STK cách nhau `,`) | `"Chặn <số_bị_chặn>/<tổng>: <ds theo thứ tự>"` (không có ai bị chặn thì `"không có"`) | Có phần tử rỗng (vd `"a,,b"`) hoặc STK sai → `"Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số"`; lô 100.000 số trên danh sách 200.000 số xong dưới 2 giây nhờ tra cứu `set` `O(1)` (Bẫy 5) |
| 4. Đo tra cứu list và set | Không nhập (dùng `SIZES = (10000, 20000, 40000)`, `queries = 2000`) | Bảng `n \| list (ms) \| set (ms)` cho 3 kích thước `n` | Dữ liệu dựng ngoài phần tính giờ; chỉ đo đúng thời gian vòng lặp `in` (Bẫy 4) |
| 5. Thoát | Không nhập | `"Đã đóng công cụ kiểm tra. Tạm biệt!"` | Lựa chọn ngoài `1–5` → `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."`, không dừng chương trình |

## 2. Luồng chương trình

```text
1. Khởi tạo index = build_index(make_blacklist())   # tạo set một lần duy nhất
2. Lặp vô hạn:
   - Gọi show_menu() và đọc lựa chọn choice (1-5)
   - Bọc xử lý trong try ... except ValueError as error -> in "Lỗi: <error>"
   - Nếu choice == "1": nhập STK, số tiền -> in check_transfer(index, ...)
   - Nếu choice == "2": nhập STK -> add_to_blacklist(index, ...) -> in thông báo kèm len(index)
   - Nếu choice == "3": nhập chuỗi lô -> screen_batch(index, ...) -> in "Chặn x/y: ..."
   - Nếu choice == "4": in tiêu đề và từng dòng kết quả bench((10000, 20000, 40000))
   - Nếu choice == "5": in lời chào tạm biệt rồi break
   - Khác: in thông báo lựa chọn không hợp lệ
```

## 3. Số đo trên máy của bạn

Máy đo: Windows 11 (NT 10.0.26200), Python 3.13.12 (`queries = 2000`, `timeit(..., number=1)`).

| n | list (ms) | set (ms) | Tỉ lệ khi n gấp đôi |
|---|---|---|---|
| 10.000 | 169.3 | 0.24 | — |
| 20.000 | 348.9 | 0.33 | `list`: ~**2,06×** \| `set`: ~**1,38×** |
| 40.000 | 691.3 | 0.30 | `list`: ~**1,98×** \| `set`: ~**0,91×** (dao động nhỏ quanh ~0,3 ms) |

## 4. Big-O của in trên list và set

- **`x in list`:** **`O(n)`** vì Python phải duyệt tuần tự từng phần tử từ đầu đến cuối danh sách. Tra `q` số trên danh sách `n` số tốn tổng cộng **`O(q × n)`**.
- **`x in set`:** **`O(1)` trung bình** vì `set` cài bằng bảng băm (băm khoá `x` để nhảy thẳng tới ô lưu trữ, không duyệt toàn bộ). Tra `q` số trên danh sách `n` số tốn tổng cộng **`O(q)`** trung bình (thời gian gần như không phụ thuộc `n`).
- Bộ nhớ phụ của `set` là `O(n)` (tương đương `list` nhưng có thêm một phần ô trống của bảng băm để giữ hệ số tải thấp).

## 5. Kết luận gửi ban quản lý

Dữ liệu đo thực tế cho thấy khi danh sách tăng gấp đôi, thời gian tra trên `list` cũng tăng gấp **~2 lần** (`169.3 → 348.9 → 691.3 ms`), còn thời gian tra trên `set` giữ ổn định quanh **0,24–0,33 ms** (ở `n = 40.000`, `set` nhanh hơn `list` khoảng **2.300 lần**). Với quy mô hàng trăm nghìn tài khoản cảnh báo và hàng triệu lượt tra mỗi ngày trên VietinBank iPay, nên chuyển hẳn sang lưu chỉ mục bằng **`set`** (chỉ dựng `build_index` một lần khi khởi động/cập nhật) để đảm bảo phản hồi tức thì và tiết kiệm tài nguyên máy chủ.
