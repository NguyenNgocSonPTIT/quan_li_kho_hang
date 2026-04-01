import sqlite3
import os

class DBManager:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.db_path = os.path.join(base_dir, 'database', 'quan_li_kho.db')

    def get_all_products(self):
        """Lấy danh sách hàng hóa đang kinh doanh"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, ma_hang, ten_hang, gia_von, gia_ban, ton_kho FROM HangHoa WHERE trang_thai = 1")
        rows = cursor.fetchall()
        conn.close()
        return rows
    def search_products(self, keyword):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        # Dùng hàm LOWER() của SQL để so sánh không phân biệt hoa thường
        query = """
            SELECT id, ma_hang, ten_hang, gia_von, gia_ban, ton_kho 
            FROM HangHoa 
            WHERE trang_thai = 1 
            AND (LOWER(ten_hang) LIKE LOWER(?) OR LOWER(ma_hang) LIKE LOWER(?))
        """
        cursor.execute(query, (f'%{keyword}%', f'%{keyword}%'))
        rows = cursor.fetchall()
        conn.close()
        return rows
    def add_product(self, data):
        """Thêm mới một sản phẩm vào Database"""
        conn = None # Khởi tạo biến conn trước
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            query = """
                INSERT INTO HangHoa (ma_hang, ten_hang, gia_von, gia_ban, ton_kho)
                VALUES (?, ?, ?, ?, ?)
            """
            # data là một tuple chứa: (ma, ten, gia_von, gia_ban, ton)
            cursor.execute(query, data)
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"🔴 LỖI SQLITE THỰC SỰ LÀ: {e}")
            print(f"🔴 Dữ liệu bạn đang cố thêm: {data}")
            print(f"Lỗi khi thêm hàng: {e}")
            return False
        finally:
            # Bùa chú ở đây: Luôn luôn đóng file dù có chuyện gì xảy ra!
            if conn:
                conn.close()
    def delete_product(self, product_id):
        """Ẩn sản phẩm đi (xóa mềm) thay vì xóa vĩnh viễn"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            # Chuyển trạng thái về 0 để không hiện lên bảng nữa
            cursor.execute("UPDATE HangHoa SET trang_thai = 0 WHERE id = ?", (product_id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Lỗi khi xóa hàng: {e}")
            return False
    def get_dashboard_data(self):
        """Tổng hợp tất cả số liệu thống kê"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 1. Thống kê chung (Số lượng, Giá trị, Hàng báo động)
        cursor.execute("SELECT COUNT(*) FROM HangHoa WHERE trang_thai = 1")
        total_sp = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(gia_von * ton_kho) FROM HangHoa WHERE trang_thai = 1")
        total_value = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM HangHoa WHERE trang_thai = 1 AND ton_kho < 5")
        low_count = cursor.fetchone()[0]

        # 2. Danh sách hàng sắp hết
        cursor.execute("SELECT ma_hang, ten_hang, ton_kho FROM HangHoa WHERE trang_thai = 1 AND ton_kho < 5")
        low_list = cursor.fetchall()

        # 3. Dữ liệu biểu đồ (Thống kê theo mã hàng để demo hoặc theo loại hàng nếu có)
        cursor.execute("SELECT ten_hang, ton_kho FROM HangHoa WHERE trang_thai = 1 LIMIT 5")
        chart_data = cursor.fetchall()

        conn.close()
        return {
            "stats": (total_sp, total_value, low_count),
            "low_list": low_list,
            "chart_data": chart_data
        }
    def get_next_product_code(self):
        """Tự động sinh mã hàng mới theo chuẩn SP001, SP002..."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Tìm cái mã có số thứ tự lớn nhất bắt đầu bằng chữ 'SP'
                # SUBSTR(ma_hang, 3) nghĩa là cắt bỏ 2 chữ 'S', 'P' đầu tiên để lấy phần số đằng sau
                query = """
                    SELECT ma_hang 
                    FROM HangHoa 
                    WHERE ma_hang LIKE 'SP%' 
                    ORDER BY CAST(SUBSTR(ma_hang, 3) AS INTEGER) DESC 
                    LIMIT 1
                """
                cursor.execute(query)
                result = cursor.fetchone()

                if result and result[0]:
                    # Nếu đã có SP005, lấy số 5 cộng thêm 1 thành 6
                    last_number = int(result[0][2:])
                    new_number = last_number + 1
                    # Format lại thành chuỗi 3 chữ số, thiếu thì bù số 0 vào trước (thành SP006)
                    return f"SP{new_number:03d}"
                else:
                    # Nếu kho đang trống trơn, khai trương bằng mã đầu tiên
                    return "SP001"
                    
        except Exception as e:
            print(f"🔴 Lỗi khi sinh mã tự động: {e}")
            return "SP999" # Mã dự phòng nếu lỗi
    def update_product(self, data):
        """Cập nhật thông tin sản phẩm đã có"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Lưu ý thứ tự: Tên, Vốn, Bán, Tồn... và Mã hàng nằm cuối cùng
                query = """
                    UPDATE HangHoa 
                    SET ten_hang = ?, gia_von = ?, gia_ban = ?, ton_kho = ?
                    WHERE ma_hang = ?
                """
                cursor.execute(query, data)
                conn.commit()
            return True
        except Exception as e:
            print(f"🔴 LỖI SQLITE KHI SỬA: {e}")
            return False
    def import_stock(self, ma_hang, so_luong_them):
        """Cộng dồn số lượng nhập mới vào tồn kho hiện tại"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # SQL thần chưởng: Tồn kho = Tồn kho cũ + Số lượng mới
                query = "UPDATE HangHoa SET ton_kho = ton_kho + ? WHERE ma_hang = ?"
                cursor.execute(query, (so_luong_them, ma_hang))
                conn.commit()
            return True
        except Exception as e:
            print(f"🔴 Lỗi khi nhập kho: {e}")
            return False
    def export_stock(self, ma_hang, so_luong_ban):
        """Trừ số lượng tồn kho khi bán hàng"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Kiểm tra xem đủ hàng để bán không
                cursor.execute("SELECT ton_kho FROM HangHoa WHERE ma_hang = ?", (ma_hang,))
                ton_hien_tai = cursor.fetchone()[0]
                
                if ton_hien_tai < so_luong_ban:
                    return False, "Không đủ hàng trong kho!"

                # Thực hiện trừ kho
                query = "UPDATE HangHoa SET ton_kho = ton_kho - ? WHERE ma_hang = ?"
                cursor.execute(query, (so_luong_ban, ma_hang))
                conn.commit()
            return True, "Thành công"
        except Exception as e:
            return False, str(e)