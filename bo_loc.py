"""Bộ lọc "Sắp xếp theo" nhiều tiêu chí trên trang tìm kiếm của Tiki: xếp nhiều lượt nhờ tính ổn định của sorted."""

import re


FIELDS = {"giá": 2, "đánh giá": 3, "đã bán": 4, "tên": 1}
ALLOWED = ("giá tăng", "giá giảm", "đánh giá giảm", "đã bán giảm", "tên tăng")


def make_products():
    """Có sẵn. Dữ liệu mẫu: list [mã, tên, giá (nghìn đồng), đánh giá, đã bán] theo thứ tự đăng bán."""
    return [["TK01", "Tai nghe Sony", 890, 4.8, 1200], ["TK02", "Sạc dự phòng Anker", 590, 4.8, 3500],
            ["TK03", "Bình giữ nhiệt Lock&Lock", 350, 4.6, 3500], ["TK04", "Chuột Logitech", 590, 4.7, 2100],
            ["TK05", "Bàn phím Akko", 1290, 4.8, 900], ["TK06", "Đèn bàn Xiaomi", 350, 4.6, 1500]]


def parse_criteria(text):
    """Tách chuỗi tiêu chí cách nhau bằng dấu phẩy (bỏ khoảng trắng, không phân biệt hoa thường, bỏ phần rỗng).

    Trả list tiêu chí theo thứ tự ưu tiên (đầu list là tiêu chí chính). Kiểm tra theo thứ tự xuất hiện:
    tiêu chí ngoài ALLOWED, tiêu chí lặp, hai chiều của cùng một trường (mâu thuẫn); cuối cùng list rỗng.
    """
    criteria = []
    seen = set()
    fields = set()

    for part in text.split(","):
        # Chuẩn hóa hoa/thường và khoảng trắng trước khi kiểm tra.
        criterion = " ".join(part.split()).lower()
        if not criterion:
            continue
        if criterion not in ALLOWED:
            raise ValueError("Tiêu chí không hợp lệ: " + criterion)
        if criterion in seen:
            raise ValueError("Tiêu chí bị lặp: " + criterion)

        field = criterion.rsplit(" ", 1)[0]
        if field in fields:
            raise ValueError("Tiêu chí mâu thuẫn: " + criterion)

        criteria.append(criterion)
        seen.add(criterion)
        fields.add(field)

    if not criteria:
        raise ValueError("Cần ít nhất một tiêu chí")
    return criteria


def sort_products(products, criteria):
    """List MỚI xếp theo criteria (list đã kiểm tra); bằng nhau ở mọi tiêu chí thì giữ thứ tự đăng bán.

    Xếp nhiều lượt bằng sorted, mỗi lượt một trường, từ tiêu chí phụ nhất tới tiêu chí chính; không sửa products.
    """
    result = list(products)
    for criterion in reversed(criteria):
        field = criterion.rsplit(" ", 1)[0]
        result = sorted(result, key=lambda product, column=FIELDS[field]: product[column],
                        reverse=criterion.endswith("giảm"))
    return result


def add_product(products, name, price_text, rating_text, sold_text):
    """Thêm sản phẩm vào cuối với mã kế tiếp (TK07, TK08, ...); trả mã."""
    name = name.strip()
    if not name:
        raise ValueError("Tên sản phẩm không được để trống")

    try:
        price = int(price_text)
    except (TypeError, ValueError):
        raise ValueError("Giá phải là số nguyên từ 1 đến 100000 (nghìn đồng)")
    if price < 1 or price > 100000:
        raise ValueError("Giá phải là số nguyên từ 1 đến 100000 (nghìn đồng)")

    if not isinstance(rating_text, str) or not re.fullmatch(r"[1-5]\.[0-9]", rating_text):
        raise ValueError("Đánh giá phải có dạng X.Y từ 1.0 đến 5.0")
    rating = float(rating_text)
    if rating < 1.0 or rating > 5.0:
        raise ValueError("Đánh giá phải có dạng X.Y từ 1.0 đến 5.0")

    try:
        sold = int(sold_text)
    except (TypeError, ValueError):
        raise ValueError("Số đã bán phải là số nguyên không âm")
    if sold < 0:
        raise ValueError("Số đã bán phải là số nguyên không âm")

    code = "TK%02d" % (len(products) + 1)
    products.append([code, name, price, rating, sold])
    return code
