# =========================================================
# PHẦN 2: SỬA LỖI (REFACTORING)
# Hệ thống quản lý hóa đơn Rikkei Coffee - Đã chuẩn hóa OOP
# =========================================================
#
# Các điểm đã sửa so với bản Legacy Code:
#   1. Bảo vệ tổng tiền bằng Name Mangling (__total_amount)
#      -> Không thể gán đè trực tiếp từ bên ngoài.
#   2. Dùng @property "total_amount" để cho phép ĐỌC (read-only)
#      số dư hóa đơn một cách an toàn, không cho phép SỬA.
#   3. Chuyển update_vat_rate() thành @classmethod, dùng "cls"
#      thay cho "self" -> thay đổi Class Attribute vat_rate
#      sẽ áp dụng đồng bộ cho TẤT CẢ hóa đơn trong hệ thống.
# =========================================================


class CoffeeOrder:
    # Thuộc tính của lớp (Class Attribute) - chia sẻ chung cho mọi hóa đơn
    vat_rate = 0.10  # Mặc định thuế VAT là 10%

    def __init__(self, table_number):
        self.table_number = table_number
        # Lỗ hổng 1 đã được sửa: thêm "__" để kích hoạt Name Mangling
        # -> bên ngoài không thể truy cập/gán đè trực tiếp self.__total_amount
        self.__total_amount = 0

    # Phương thức thêm tiền món ăn vào hóa đơn
    def add_item(self, price):
        if price > 0:
            self.__total_amount += price

    # ----------------------------------------------------
    # @property: cho phép ĐỌC tổng tiền một cách an toàn
    # Gọi như thuộc tính thông thường: order.total_amount
    # KHÔNG có setter tương ứng -> không thể gán đè từ ngoài
    # ----------------------------------------------------
    @property
    def total_amount(self):
        return self.__total_amount

    # Tính tổng tiền khách phải trả (đã cộng VAT)
    def calculate_final_bill(self):
        return self.__total_amount + (self.__total_amount * self.vat_rate)

    # ----------------------------------------------------
    # Lỗ hổng 2 đã được sửa: dùng @classmethod + "cls"
    # -> Thay đổi vat_rate ở cấp Class Attribute
    # -> Áp dụng đồng bộ cho TẤT CẢ đối tượng (cũ và mới)
    # ----------------------------------------------------
    @classmethod
    def update_vat_rate(cls, new_rate):
        cls.vat_rate = new_rate


# =========================================================
# KỊCH BẢN KIỂM CHỨNG (sau khi đã sửa lỗi)
# =========================================================
if __name__ == "__main__":
    # Khách vào quán, hệ thống mở hóa đơn cho 2 bàn
    order_table1 = CoffeeOrder("Bàn 1")
    order_table2 = CoffeeOrder("Bàn 2")

    # Khách gọi món
    order_table1.add_item(50000)  # Bàn 1 gọi Cà phê sữa
    order_table2.add_item(30000)  # Bàn 2 gọi Trà đào

    # ---------------------------------------------------------------
    # 1. Thử kịch bản "nhân viên gian lận" gán đè tổng tiền Bàn 1 về 0
    #    -> Vì total_amount giờ chỉ là @property (read-only),
    #       hành động gán sẽ gây lỗi AttributeError.
    #    Ta bắt lỗi (try/except) để minh chứng việc gán đè đã bị chặn,
    #    đồng thời chương trình vẫn chạy tiếp bình thường.
    # ---------------------------------------------------------------
    try:
        order_table1.total_amount = 0
        print("[CẢNH BÁO] Gán đè total_amount đã thành công -> Hệ thống KHÔNG an toàn!")
    except AttributeError as e:
        print(f"[AN TOÀN] Không thể gán đè total_amount từ bên ngoài. Lỗi: {e}")

    # ---------------------------------------------------------------
    # 2. Quản lý chi nhánh cập nhật thuế VAT xuống 8% (0.08)
    #    -> Gọi qua CLASS (CoffeeOrder), không cần qua một bàn cụ thể,
    #       thể hiện đúng bản chất "thay đổi cấu hình chung của hệ thống".
    # ---------------------------------------------------------------
    CoffeeOrder.update_vat_rate(0.08)

    # ---------------------------------------------------------------
    # In kết quả kiểm chứng
    # ---------------------------------------------------------------
    print("-" * 60)
    print(f"Tổng tiền Bàn 1 (chưa VAT, chỉ đọc) : {order_table1.total_amount:,.0f} VNĐ")
    print(f"Tổng tiền Bàn 1 (sau VAT)           : {order_table1.calculate_final_bill():,.0f} VNĐ")
    print(f"Tổng tiền Bàn 2 (sau VAT)           : {order_table2.calculate_final_bill():,.0f} VNĐ")
    print("-" * 60)
    print(f"Thuế VAT đang áp dụng cho Bàn 1     : {order_table1.vat_rate}")
    print(f"Thuế VAT đang áp dụng cho Bàn 2     : {order_table2.vat_rate}")
