# Phân tích và thiết kế: đọc số tiền người dùng nhập

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `digits_value(digits)` | `digits: str` | `int` (ví dụ `"2024"` -> `2024`, `"007"` -> `7`, `"0"` -> `0`) | Chuỗi rỗng `""` hoặc chứa ký tự không thuộc `"0123456789"` (như `"12a"`, `"-5"`) -> `None` |
| `parse_amount(text)` | `text: str` | `int` (ví dụ `"50000"` -> `50000`, `" 20.000 đ "` -> `20000`, `"0"` -> `0`) | Bẫy 1 (`"đ"`), Bẫy 2 (`"1.23.456"`, `"1234.567"`, `".500"`, `"1.000."`, `"1..000"`), Bẫy 3 (`"12a"`, `"-5.000"`, `"5,000"`), Bẫy 4 (`""`, `"   "`) -> đều trả về `None` |
| `total_amounts(texts)` | `texts: list[str]` | `tuple[int, int]` gồm `(tổng tiền hợp lệ, số dòng sai)` | Bẫy 5: dòng sai không cộng vào tổng, tăng bộ đếm dòng sai thêm 1 và không dừng chương trình (`["120.000đ", "85.500", "abc", "1.000.000đ"]` -> `(1205500, 1)`); list rỗng `[]` -> `(0, 0)` |

## 2. Ba câu hỏi kiểm tra

| Câu hỏi | `digits_value(digits)` | `total_amounts(texts)` |
|---|---|---|
| Cơ sở | `digits == ""` -> trả về `None`; ký tự cuối không phải chữ số -> trả về `None`; `len(digits) == 1` (và là chữ số) -> trả về `DIGITS.index(digits[-1])` | `texts == []` (danh sách rỗng) -> trả về `(0, 0)` |
| Phần ghép | `prefix_value = digits_value(digits[:-1])`; nếu `prefix_value is None` thì trả về `None`, ngược lại trả về `prefix_value * 10 + DIGITS.index(digits[-1])` | `rest_total, rest_invalid = total_amounts(texts[1:])`; đọc `amount = parse_amount(texts[0])`: nếu `amount is None` trả về `(rest_total, rest_invalid + 1)`, ngược lại trả về `(rest_total + amount, rest_invalid)` |
| Tiến về cơ sở | Mỗi lần gọi cắt bỏ ký tự cuối (`digits[:-1]`), độ dài chuỗi giảm đúng 1 nên chắc chắn chạm độ dài 1 | Mỗi lần gọi bỏ phần tử đầu (`texts[1:]`), độ dài danh sách giảm đúng 1 nên chắc chắn chạm danh sách rỗng `[]` |

## 3. Chạy tay `digits_value("305")`; `None` được truyền lên thế nào

- **Đi xuống (gọi đệ quy):**
  1. `digits_value("305")`: ký tự cuối `'5'` hợp lệ (5), gọi `digits_value("30")`.
  2. `digits_value("30")`: ký tự cuối `'0'` hợp lệ (0), gọi `digits_value("3")`.
  3. `digits_value("3")`: ký tự cuối `'3'` hợp lệ (3), `len == 1` (cơ sở) -> trả về `3`.
- **Quay lên (ghép kết quả):**
  1. `digits_value("30")` nhận `prefix_value = 3` -> trả về `3 * 10 + 0 = 30`.
  2. `digits_value("305")` nhận `prefix_value = 30` -> trả về `30 * 10 + 5 = 305`.
- **Cách `None` được truyền lên khi gặp ký tự lạ (ví dụ `digits_value("1a5")`):**
  - `digits_value("1a5")` thấy `'5'` hợp lệ -> gọi `digits_value("1a")`.
  - `digits_value("1a")` thấy `'a' not in DIGITS` -> trả về `None` ngay lập tức mà không gọi tiếp.
  - Tầng trên `digits_value("1a5")` kiểm tra `if prefix_value is None: return None` nên không thực hiện phép nhân `None * 10` (tránh lỗi `TypeError`) mà truyền thẳng `None` lên các tầng trên cho đến lời gọi gốc.

## 4. Các bước của `parse_amount`

1. **Bỏ khoảng trắng hai đầu:** `cleaned = text.strip()`.
2. **Bỏ chữ `đ` ở cuối (nếu có) và khoảng trắng trước nó:** nếu `cleaned.endswith("đ")` thì `cleaned = cleaned[:-1].strip()`.
3. **Kiểm tra chuỗi rỗng:** nếu `cleaned == ""` thì trả về `None`.
4. **Kiểm tra định dạng dấu chấm hàng nghìn (nếu có `.`):** tách `groups = cleaned.split(".")`; nhóm đầu phải có độ dài `1..3`, mọi nhóm sau có độ dài đúng `3`; nếu đạt thì nối lại thành chuỗi `digits = "".join(groups)`.
5. **Đọc giá trị chữ số:** gọi `digits_value(digits)`.

**Vì sao phải đúng thứ tự này:**
- Phải bỏ khoảng trắng hai đầu trước khi kiểm tra `endswith("đ")`, nếu không `" 20.000 đ "` có dấu cách sau `đ` sẽ không nhận ra chữ `đ`.
- Phải bỏ `đ` và khoảng trắng trước nó trước khi kiểm tra rỗng và tách nhóm dấu chấm, để loại chuỗi chỉ có `"đ"` và tránh nhóm cuối bị dính chữ `đ` (như `"567đ"` có độ dài 4 thay vì 3).
- Phải kiểm tra quy tắc nhóm dấu chấm trước khi bỏ dấu chấm để đưa vào `digits_value`, vì sau khi nối thành chuỗi chữ số sẽ mất vị trí dấu chấm.

## 5. Bỏ chữ số cuối và bỏ chữ số đầu

- **Bỏ chữ số cuối (`digits[:-1]`):** chỉ cần `prefix_value * 10 + last_digit`. Công thức ngắn gọn, không cần biết độ dài chuỗi hay tính lũy thừa của 10.
- **Bỏ chữ số đầu (`digits[1:]`):** cần biết **độ dài của phần còn lại** (`len(digits) - 1`) để nhân chữ số đầu với `10 ** (len(digits) - 1)` rồi cộng với `digits_value(digits[1:])` (ví dụ `"305"` = `3 * 10^2 + digits_value("05")`). Cách bỏ chữ số cuối đơn giản và tự nhiên hơn.

## 6. Bộ dữ liệu thử

| STT | Bẫy phủ | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Bẫy 1 (chữ `đ`, khoảng trắng) | `parse_amount(" 20.000 đ ")` | `20000` | `20000` |
| 2 | Bẫy 1 (chỉ có chữ `đ`) | `parse_amount("đ")` | `None` | `None` |
| 3 | Bẫy 2 (nhóm chữ số sai) | `parse_amount("1.23.456")` | `None` | `None` |
| 4 | Bẫy 2 (dấu chấm đầu/cuối) | `parse_amount(".500")` | `None` | `None` |
| 5 | Bẫy 3 (ký tự lạ) | `parse_amount("12a")` | `None` | `None` |
| 6 | Bẫy 4 (chuỗi rỗng và số 0) | `parse_amount("")` / `parse_amount("0")` | `None` / `0` | `None` / `0` |
| 7 | Bẫy 5 (tổng có dòng sai) | `total_amounts(["120.000đ", "85.500", "abc", "1.000.000đ"])` | `(1205500, 1)` | `(1205500, 1)` |

## 7. Độ phức tạp

- **`digits_value(digits)`** với `d` là số chữ số:
  - Gọi đệ quy `d` tầng. Ở mỗi tầng, phép cắt chuỗi `digits[:-1]` sao chép chuỗi có độ dài giảm dần `d-1, d-2, ..., 1` nên tổng thời gian là `O(d^2)` (nếu không tính chi phí cắt chuỗi bằng cách dùng chỉ số thì là `O(d)`).
- **`total_amounts(texts)`** với `n` là số dòng, mỗi dòng tối đa `d` chữ số:
  - Gọi đệ quy `n` tầng; mỗi tầng gọi `parse_amount` tốn `O(d^2)` và cắt danh sách `texts[1:]` tốn `O(n)` ở tầng đầu giảm dần về `1` (tổng chi phí cắt list là `O(n^2)`).
  - Do đó tổng độ phức tạp thời gian là `O(n^2 + n * d^2)` (nếu chỉ tính công việc xử lý từng dòng mà không tính cắt slice thì là `O(n * d)`).
