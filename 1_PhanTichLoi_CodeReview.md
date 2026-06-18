# PHẦN 1: PHÂN TÍCH LỖI (CODE REVIEW)
## Bài tập: Lỗi Bảo Mật Hóa Đơn Và Đồng Bộ Thuế VAT — Rikkei Coffee

---

### Câu 1: Việc gán trực tiếp `order_table1.total_amount = 0` từ bên ngoài đang vi phạm tính chất cốt lõi nào?

Đây là vi phạm tính chất **Đóng gói (Encapsulation)** — một trong bốn tính chất cốt lõi của Lập trình Hướng đối tượng (OOP).

Theo nguyên lý đóng gói, dữ liệu nội bộ (state) của một đối tượng cần được che giấu khỏi thế giới bên ngoài, và chỉ nên được truy cập hoặc thay đổi thông qua các phương thức (method) do class quy định, để đảm bảo dữ liệu luôn hợp lệ và được kiểm soát.

Vì `total_amount` đang là thuộc tính `public`, bất kỳ đoạn code nào bên ngoài class đều có thể gán lại giá trị này một cách tùy tiện (`order_table1.total_amount = 0`) mà không cần đi qua bất kỳ logic kiểm tra hay xác thực nào. Đây chính là lỗ hổng khiến nhân viên gian lận có thể "tự ý" xóa sạch hóa đơn để chiếm đoạt tiền mà hệ thống không hề biết.

---

### Câu 2: Cần đổi tên thuộc tính `total_amount` thành gì để kích hoạt Name Mangling trong Python?

Cần đổi tên thuộc tính thành **`__total_amount`** (thêm hai dấu gạch dưới `__` ở phía trước).

Trong Python, khi một thuộc tính được đặt tên với tiền tố hai dấu gạch dưới (`__attribute`), Python sẽ tự động thực hiện cơ chế **Name Mangling**: tên thuộc tính sẽ được "biến đổi" nội bộ thành `_ClassName__attribute` (ví dụ: `_CoffeeOrder__total_amount`).

Việc này giúp:
- Truy cập từ bên ngoài như `order_table1.total_amount` sẽ báo lỗi `AttributeError` vì thuộc tính không còn tồn tại với tên cũ.
- Người dùng bên ngoài rất khó (không hoàn toàn không thể, nhưng bị cản trở mạnh) cố ý truy cập trực tiếp vào biến để sửa đổi, từ đó bảo vệ tính toàn vẹn dữ liệu của hóa đơn.

---

### Câu 3: Sau khi che giấu `total_amount`, muốn các phần khác vẫn xem được tổng tiền (chỉ đọc) thì dùng Decorator nào?

Sử dụng decorator **`@property`**.

`@property` cho phép định nghĩa một phương thức nhưng gọi nó giống như đang truy cập một thuộc tính thông thường (không cần dấu `()`). Ví dụ:

```python
@property
def total_amount(self):
    return self.__total_amount
```

Khi đó, người dùng bên ngoài có thể đọc giá trị bằng `order_table1.total_amount` (chỉ đọc — read-only), nhưng **không thể gán giá trị mới** theo kiểu `order_table1.total_amount = 0` (vì chưa định nghĩa thêm `@total_amount.setter`), nên sẽ báo lỗi `AttributeError: can't set attribute`. Đây là cách an toàn để vừa cho phép đọc dữ liệu, vừa ngăn chặn việc ghi đè tùy tiện từ bên ngoài.

---

### Câu 4: Tại dòng `self.vat_rate = new_rate` trong `update_vat_rate`, Python thực chất đang làm gì?

Dòng lệnh này **không** cập nhật biến Class Attribute `vat_rate` đã được định nghĩa ở cấp độ class. Thay vào đó, Python đang **tạo mới (hoặc gán) một Instance Attribute** có cùng tên `vat_rate`, chỉ tồn tại riêng trên đối tượng (instance) đang gọi hàm — cụ thể ở đây là `order_table1`.

Giải thích cơ chế:
- `vat_rate = 0.10` khai báo ở cấp class là **Class Attribute**, được chia sẻ chung cho tất cả các instance (mọi đối tượng `CoffeeOrder` đều có thể đọc được giá trị này nếu chưa có instance attribute cùng tên che nó).
- Khi gọi `self.vat_rate = new_rate`, Python thấy đây là phép **gán (assignment)** thông qua `self`, nên nó sẽ tạo ra một thuộc tính **mới ở cấp instance** (`order_table1.__dict__['vat_rate']`), thuộc tính này sẽ **che (shadow)** Class Attribute `vat_rate` chỉ đối với riêng đối tượng `order_table1`.
- Kết quả: `order_table1.vat_rate` trỏ tới Instance Attribute mới (0.08), trong khi `order_table2.vat_rate` vẫn đọc từ Class Attribute gốc (0.10) vì `order_table2` không có instance attribute riêng nào che nó.

Đây chính là nguyên nhân gây ra **lỗi đồng bộ thuế VAT**: chỉ bàn nào gọi `update_vat_rate()` mới có VAT riêng, các bàn khác vẫn dùng giá trị chung cũ.

---

### Câu 5: Để hàm cập nhật thuế thay đổi `vat_rate` cho toàn bộ hóa đơn, cần Decorator nào và thay `self` bằng tham số gì?

Cần dùng decorator **`@classmethod`**, và thay tham số `self` bằng **`cls`**.

```python
@classmethod
def update_vat_rate(cls, new_rate):
    cls.vat_rate = new_rate
```

Giải thích:
- `@classmethod` biến phương thức thành một **Class Method**: phương thức này được gọi trên class (hoặc trên instance, nhưng vẫn tác động ở cấp class), tham số đầu tiên không phải là `self` (đại diện cho một instance cụ thể) mà là `cls` (đại diện cho **chính class** đó).
- Khi thực hiện `cls.vat_rate = new_rate`, Python sẽ cập nhật trực tiếp **Class Attribute** `vat_rate`. Vì tất cả các instance (`order_table1`, `order_table2`, ...) đều tham chiếu đến cùng một Class Attribute này (miễn là chúng không có instance attribute riêng che nó), nên khi Class Attribute thay đổi, **mọi hóa đơn hiện có và sẽ tạo trong tương lai đều tự động nhận mức thuế mới** — đúng với yêu cầu nghiệp vụ "quản lý chỉ cần cập nhật một lần và mọi hóa đơn phải tự động áp dụng mức thuế mới".
