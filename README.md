# [Vận dụng cơ bản] Lỗi Bảo Mật Hóa Đơn Và Đồng Bộ Thuế VAT — Rikkei Coffee

## Cấu trúc bài làm

```
RikkeiCoffee_BaiTap/
├── README.md                              <- File này
├── 1_PhanTichLoi_CodeReview.md             <- Phần (1): Trả lời 5 câu hỏi phân tích lỗi
└── source_code/
    └── coffee_order_fixed.py               <- Phần (2): Code đã sửa lỗi (Refactoring)
```

## Tóm tắt 2 lỗi đã sửa

| Lỗi | Nguyên nhân | Cách sửa |
|---|---|---|
| **Lỗ hổng bảo mật** | `total_amount` là thuộc tính `public` | Đổi thành `__total_amount` (Name Mangling) + thêm `@property` chỉ-đọc |
| **Lỗi đồng bộ VAT** | `update_vat_rate` là Instance Method, `self.vat_rate = ...` tạo Instance Attribute riêng che Class Attribute | Chuyển thành `@classmethod`, dùng `cls.vat_rate = ...` để sửa đúng Class Attribute chung |

## Cách chạy thử

```bash
cd source_code
python3 coffee_order_fixed.py
```

### Kết quả mong đợi

```
[AN TOÀN] Không thể gán đè total_amount từ bên ngoài. Lỗi: property 'total_amount' of 'CoffeeOrder' object has no setter
------------------------------------------------------------
Tổng tiền Bàn 1 (chưa VAT, chỉ đọc) : 50,000 VNĐ
Tổng tiền Bàn 1 (sau VAT)           : 54,000 VNĐ
Tổng tiền Bàn 2 (sau VAT)           : 32,400 VNĐ
------------------------------------------------------------
Thuế VAT đang áp dụng cho Bàn 1     : 0.08
Thuế VAT đang áp dụng cho Bàn 2     : 0.08
```

✅ Bàn 1 không bị gán đè tổng tiền (vẫn giữ đúng 50,000 VNĐ).
✅ Cả Bàn 1 và Bàn 2 đều đồng bộ thuế VAT mới 8% sau khi quản lý cập nhật.
