"""Kiểm tra tài khoản nhận tiền với danh sách cảnh báo lừa đảo của VietinBank."""
import timeit


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    clean = text.replace(" ", "").replace("-", "")
    if not (9 <= len(clean) <= 14 and clean.isascii() and clean.isdigit()):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return clean


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    return {normalize_account(account) for account in accounts}


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    thong_bao_tien = "Số tiền phải là số nguyên từ 10000 trở lên"
    if isinstance(amount_text, bool):
        raise ValueError(thong_bao_tien)
    try:
        amount = int(str(amount_text).strip())
    except ValueError:
        raise ValueError(thong_bao_tien)
    if amount < 10000:
        raise ValueError(thong_bao_tien)

    # Tra cứu trong set (bảng băm): O(1) trung bình.
    if account in index:
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    parts = batch_text.split(",") 
    blocked = []
    for raw in parts:
        account = normalize_account(raw)
        if account in index:  # O(1) trung bình -> cả lô O(m)
            blocked.append(account)
    return len(blocked), len(parts), blocked


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    rows = []
    for n in sizes:
        ds_list = [f"{100000000 + i}" for i in range(n)]
        ds_set = set(ds_list)
        # Dùng các số không có trong danh sách để phản ánh đúng trường hợp xấu nhất của list.
        to_find = [f"{900000000 + i}" for i in range(queries)]

        def search_list():
            found = 0
            for acc in to_find:
                if acc in ds_list:
                    found += 1
            return found

        def search_set():
            found = 0
            for acc in to_find:
                if acc in ds_set:
                    found += 1
            return found

        ms_list = round(timeit.timeit(search_list, number=1) * 1000, 1)
        ms_set = round(timeit.timeit(search_set, number=1) * 1000, 2)
        rows.append((n, ms_list, ms_set))
    return rows
