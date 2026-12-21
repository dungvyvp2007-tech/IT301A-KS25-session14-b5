# PHÂN TÍCH & THIẾT KẾ — VIETINBANK ACCOUNT WATCHLIST CLI

## 1. Input / Output & Xử lý Edge Cases

### Chuẩn hóa số tài khoản
- Loại bỏ khoảng trắng (` `) và dấu gạch ngang (`-`).
- Hợp lệ khi chuỗi sau chuẩn hóa chỉ gồm chữ số (`isdigit()`) và có độ dài từ **9 đến 14** ký tự.

### Bảng đặc tả theo chức năng

| Chức năng | Input | Output bình thường | Edge cases / Bẫy |
| :--- | :--- | :--- | :--- |
| **1. Kiểm tra giao dịch** | Số tài khoản, số tiền (nguyên >= 10000) | `CHẶN: tài khoản <số> nằm trong danh sách cảnh báo` hoặc `Cho phép chuyển <tiền>đ tới <số>` | **Bẫy 1:** `1903 5566 7788` -> `190355667788`.<br>**Bẫy 2:** <9 hoặc >14 số, có chữ, rỗng -> `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`; tiền <10000, âm, thập phân, chữ -> `Lỗi: Số tiền phải là số nguyên từ 10000 trở lên`. |
| **2. Thêm tài khoản cảnh báo** | Số tài khoản mới | Đã thêm vào `watchlist` (xác nhận thành công) | **Bẫy 1 & 3:** Chuẩn hóa trước khi kiểm tra; nếu đã tồn tại (dù viết khác kiểu) -> `Lỗi: Tài khoản đã có trong danh sách cảnh báo`.<br>**Bẫy 2:** Sai định dạng -> báo lỗi tài khoản. |
| **3. Kiểm tra một lô** | Chuỗi các số cách nhau dấu phẩy | Số bị chặn / tổng số hợp lệ + danh sách số bị chặn theo thứ tự nhập | **Bẫy 1:** Chuẩn hóa từng số.<br>**Bẫy 2:** Bỏ qua/ghi nhận lỗi số không hợp lệ mà không làm sập chương trình.<br>**Bẫy 5:** 100.000 số trên danh sách 200.000 số dùng `set` (mục tiêu < 2s). |
| **4. Đo tra cứu list & set** | `n` in `{10000, 20000, 40000}`, `q = 2000` | Bảng `n \| list (ms) \| set (ms)` | **Bẫy 4:** Sinh dữ liệu & `set` ngoài `timeit`; chỉ đo vòng lặp `x in ...`. |
| **5. Thoát** | Lựa chọn `5` | Kết thúc vòng lặp CLI an toàn | Nhập sai lựa chọn menu (chữ, số ngoài `1-5`, rỗng) -> báo lỗi và in lại menu. |

## 2. Luồng chương trình (Mã giả)

```text
watchlist = set(make_blacklist())
LOOP:
    in menu (1..5)
    chon = input("Chọn chức năng (1-5): ").strip()
    IF chon == "1":
        nhap acc, amount -> chuan_hoa, kiem_tra -> in CHẶN / Cho phép / Lỗi
    ELSE IF chon == "2":
        nhap acc -> chuan_hoa, kiem_tra -> neu chua co thi them, nguoc lai bao Lỗi
    ELSE IF chon == "3":
        nhap batch -> tach theo ',' -> chuan_hoa tung so -> loc so bi chan theo thu tu -> in thong ke
    ELSE IF chon == "4":
        chay benchmark_lookup([10000, 20000, 40000], 2000) -> in bang ms
    ELSE IF chon == "5":
        BREAK
    ELSE:
        in "Lỗi: Lựa chọn không hợp lệ"
3. Độ phức tạp thuật toán (Big-O)Tra cứu in trên list: $O(n)$ thời gian trung bình và tệ nhất (duyệt tuyến tính).Tra cứu in trên set: $O(1)$ thời gian trung bình (hash table), $O(n)$ tệ nhất (hiếm, khi xung đột băm nghiêm trọng).Tổng chi phí tra $q$ số trên danh sách kích thước $n$:Dùng list: $O(q \cdot n)$.Dùng set: $O(q)$ trung bình.4. Bảng số đo chức năng 4 & Kết luận gửi Ban quản lýLưu ý: Giá trị bên dưới là số tham chiếu từ đề bài (Python 3.13); hãy thay bằng kết quả chạy timeit thực tế trên máy nộp bài trước khi chốt báo cáo.nlist (ms)set (ms)Hệ số tăng list khi n gấp đôiHệ số tăng set khi n gấp đôi10000170.20.22--20000310.70.28~1.8x - 2.0x~1.0x - 1.3x40000664.50.24~2.0x - 2.1x~1.0x (xấp xỉ hằng số)
