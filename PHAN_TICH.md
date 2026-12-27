# Phân tích và thiết kế: bộ lọc sắp xếp Tiki

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sản phẩm | Chọn `1` | Danh sách theo thứ tự đăng bán, đánh số từ 1 | Không có bẫy dữ liệu |
| 2. Sắp xếp | Chọn `2`, sau đó chuỗi tiêu chí cách nhau bằng dấu phẩy | `Sắp xếp theo: <tc1> > <tc2>` rồi danh sách đã xếp | `Lỗi: Tiêu chí không hợp lệ: <tc>`, `Lỗi: Tiêu chí bị lặp: <tc>`, `Lỗi: Tiêu chí mâu thuẫn: <tc>`, `Lỗi: Cần ít nhất một tiêu chí` |
| 3. Đăng bán | Chọn `3`, tên, giá, đánh giá, số đã bán | `Đã đăng bán TK07` và sản phẩm được thêm vào cuối | `Lỗi: Tên sản phẩm không được để trống`, `Lỗi: Giá phải là số nguyên từ 1 đến 100000 (nghìn đồng)`, `Lỗi: Đánh giá phải có dạng X.Y từ 1.0 đến 5.0`, `Lỗi: Số đã bán phải là số nguyên không âm` |
| 4. Thoát | Chọn `4` | `Tạm biệt!` rồi kết thúc | Chọn khác 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Các lỗi nghiệp vụ được bắt trong `main.py`; chương trình quay lại menu và không dừng.

## 2. Luồng chương trình

1. Tạo danh sách mẫu `products` theo thứ tự đăng bán.
2. In menu chính và đọc lựa chọn.
3. Với chức năng 1, gọi `show_rows(products)`.
4. Với chức năng 2, chuẩn hóa và kiểm tra chuỗi bằng `parse_criteria`, rồi gọi `sort_products` và `show_rows`.
5. Với chức năng 3, đọc 4 trường, gọi `add_product`; chỉ thêm dữ liệu sau khi tất cả trường hợp lệ.
6. Với chức năng 4, in lời chào và kết thúc.
7. Với lựa chọn sai hoặc lỗi dữ liệu, in thông báo rồi quay lại bước 2.

## 3. Xếp nhiều lượt và tính ổn định: chạy tay

Với `giá tăng, đánh giá giảm`, thứ tự ưu tiên là giá tăng trước, đánh giá giảm sau. Vì `sorted` ổn định, xếp từ tiêu chí phụ nhất (`đánh giá giảm`) rồi tới tiêu chí chính (`giá tăng`):

1. Ban đầu: `TK01, TK02, TK03, TK04, TK05, TK06`.
2. Xếp đánh giá giảm: `TK01, TK02, TK05, TK04, TK03, TK06`.
3. Xếp giá tăng: `TK03, TK06, TK02, TK04, TK01, TK05`.

Lượt giá tăng giữ nguyên thứ tự của các sản phẩm có cùng giá; do đó `TK03` đứng trước `TK06` vì đánh giá bằng nhau và thứ tự đăng bán được giữ. Nếu xếp giá trước rồi đánh giá sau, lượt đánh giá sẽ làm mất thứ tự ưu tiên của giá.

## 4. So với khóa tuple; Big-O

Một lần `sorted` với khóa tuple chỉ viết được khi mọi tiêu chí có thể biểu diễn bằng một tuple cùng thứ tự và cùng chiều. Với tiêu chí tăng/giảm hỗn hợp, cần đảo dấu hoặc tạo khóa đặc biệt; nếu dữ liệu là kiểu không so sánh được thì khó hoặc không thể. Bộ lọc này chọn nhiều lượt vì mỗi lượt chỉ cần một khóa đơn giản, có thể đổi chiều bằng `reverse`, đồng thời tái dùng tính ổn định.

Với `n` sản phẩm và `c` tiêu chí, mỗi lượt `sorted` tốn `O(n log n)`; tổng là `O(c n log n)`, bộ nhớ tạm của mỗi lượt là `O(n)`. Kết quả luôn là list mới, không sửa danh sách gốc.

## 5. Lưu đồ đọc chuỗi tiêu chí

```text
Bắt đầu
  -> Tách text tại dấu phẩy
  -> Với từng phần:
       -> Chuẩn hóa: bỏ khoảng trắng thừa, đổi hoa thành thường
       -> Bỏ phần rỗng
       -> Không nằm trong ALLOWED? -> báo "Tiêu chí không hợp lệ"
       -> Đã thấy đúng tiêu chí? -> báo "Tiêu chí bị lặp"
       -> Cùng trường nhưng chiều khác? -> báo "Tiêu chí mâu thuẫn"
       -> Ghi tiêu chí và trường đã thấy
  -> Hết chuỗi:
       -> Không có tiêu chí? -> báo "Cần ít nhất một tiêu chí"
       -> Ngược lại -> trả list tiêu chí
```
