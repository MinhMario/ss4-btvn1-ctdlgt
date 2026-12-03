"""Đọc số tiền người dùng nhập ở ô "Số tiền chuyển" trên ví MoMo."""


DIGITS = "0123456789"


def digits_value(digits):
    """Giá trị số nguyên của chuỗi chỉ gồm chữ số, ví dụ "2024" thành 2024; chuỗi rỗng hoặc có ký tự khác chữ số trả về None."""
    # Trường hợp cơ sở: chuỗi rỗng là không hợp lệ
    if digits == "":
        return None

    last_char = digits[-1]
    if last_char not in DIGITS:
        return None

    last_digit = DIGITS.index(last_char)
    # Trường hợp cơ sở: chuỗi chỉ còn 1 chữ số hợp lệ
    if len(digits) == 1:
        return last_digit

    # Phần ghép: giá trị phần đầu * 10 + chữ số cuối
    prefix_value = digits_value(digits[:-1])
    if prefix_value is None:
        return None
    return prefix_value * 10 + last_digit


def parse_amount(text):
    """Số tiền (số nguyên) từ chuỗi người dùng nhập, ví dụ " 1.234.567đ " thành 1234567; không hợp lệ trả về None."""
    cleaned = text.strip()
    if cleaned.endswith("đ"):
        cleaned = cleaned[:-1].strip()
    if cleaned == "":
        return None

    if "." in cleaned:
        groups = cleaned.split(".")
        # Nhóm đầu phải có 1 đến 3 chữ số
        if not (1 <= len(groups[0]) <= 3):
            return None
        # Mỗi nhóm sau phải có đúng 3 chữ số
        for group in groups[1:]:
            if len(group) != 3:
                return None
        digits = "".join(groups)
    else:
        digits = cleaned

    return digits_value(digits)


def total_amounts(texts):
    """Bộ (tổng các số tiền hợp lệ, số dòng không hợp lệ) của list chuỗi texts."""
    # Trường hợp cơ sở: danh sách rỗng có tổng 0 và 0 dòng sai
    if not texts:
        return (0, 0)

    # Phần ghép: xử lý dòng đầu rồi cộng gộp với kết quả của phần còn lại
    rest_total, rest_invalid = total_amounts(texts[1:])
    amount = parse_amount(texts[0])
    if amount is None:
        return (rest_total, rest_invalid + 1)
    return (rest_total + amount, rest_invalid)


if __name__ == "__main__":
    for text in ("50000", "1.234.567đ", " 20.000 đ ", "0", "1.23.456", "12a", "", ".500", "1.000."):
        print(repr(text), "->", parse_amount(text))
    print("Tổng hóa đơn chia nhóm:", total_amounts(["120.000đ", "85.500", "abc", "1.000.000đ"]))
