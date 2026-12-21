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
    cleaned = text.strip().replace(" ", "").replace("-", "")
    if not cleaned.isdigit() or not (9 <= len(cleaned) <= 14):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return cleaned


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    index = set()
    for acc in accounts:
        # Bỏ qua mục lỗi nếu dữ liệu mẫu có rác, vẫn chuẩn hóa số hợp lệ
        try:
            index.add(normalize_account(acc))
        except ValueError:
            continue
    return index


def _parse_amount(amount_text):
    """Kiểm tra số tiền là số nguyên >= 10000."""
    raw = amount_text.strip()
    # Chỉ chấp nhận số nguyên dương thuần chữ số (loại số âm, thập phân, chữ)
    if not raw.isdigit():
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")
    value = int(raw)
    if value < 10000:
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")
    return value


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    amount = _parse_amount(amount_text)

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
    items = [part.strip() for part in batch_text.split(",")]
    # Lọc bỏ chuỗi rỗng hoàn toàn do dấu phẩy thừa
    items = [part for part in items if part != ""]

    blocked = []
    total = 0

    for raw_acc in items:
        try:
            account = normalize_account(raw_acc)
        except ValueError:
            # Không dừng toàn lô nếu có 1 số sai định dạng
            continue
        total += 1
        if account in index:
            blocked.append(account)

    return len(blocked), total, blocked


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    results = []

    for n in sizes:
        # Dựng dữ liệu và cấu trúc ngoài phần timeit (Bẫy 4)
        data_list = [f"{190300000000 + i:012d}" for i in range(n)]
        data_set = set(data_list)
        query_items = [
            f"{190300000000 + ((i * 13) % (n * 2)):012d}"
            for i in range(queries)
        ]

        list_sec = timeit.timeit(
            stmt="for q in query_items: _ = q in data_list",
            globals={"query_items": query_items, "data_list": data_list},
            number=1,
        )
        set_sec = timeit.timeit(
            stmt="for q in query_items: _ = q in data_set",
            globals={"query_items": query_items, "data_set": data_set},
            number=1,
        )

        results.append((n, list_sec * 1000.0, set_sec * 1000.0))

    return results
