from views.main_view import MainView
from models.db_manager import DBManager
from views.add_product_view import AddProductDialog
from PyQt5.QtWidgets import QMessageBox, QVBoxLayout, QTableWidgetItem, QFileDialog, QInputDialog
from PyQt5.QtChart import QChart, QChartView, QPieSeries
from PyQt5.QtGui import QPainter
from PyQt5.QtCore import Qt
import pandas as pd
import sqlite3

class MainController:
    def __init__(self):
        self.view = MainView()
        self.db = DBManager()
        
        # Tìm cái khung StackedWidget (Dù Sơn đặt tên là gì nó cũng sẽ cố tìm)
        self.stack = self._find_stacked_widget()
        
        self.connect_signals()
        self.switch_to_products() # Mở app vào trang hàng hóa cho chắc chắn
        
    def _find_stacked_widget(self):
        """Hàm tự động tìm StackedWidget để tránh lỗi AttributeError"""
        # Thử tìm theo tên Sơn đặt trong ảnh lúc nãy
        if hasattr(self.view, 'page_ban_hang') and not isinstance(self.view.page_ban_hang, QTableWidgetItem):
            return self.view.page_ban_hang
        # Thử tìm theo tên mặc định
        if hasattr(self.view, 'stackedWidget'):
            return self.view.stackedWidget
        return None

    def connect_signals(self):
        """Kết nối các nút bấm - Chỉ kết nối nếu tìm thấy nút trên giao diện"""
        # 1. Các nút Menu Sidebar
        if hasattr(self.view, 'btn_tong_quan'):
            self.view.btn_tong_quan.clicked.connect(self.switch_to_dashboard)
        if hasattr(self.view, 'btn_hang_hoa'):
            self.view.btn_hang_hoa.clicked.connect(self.switch_to_products)
        # Kiểm tra cả 2 tên nút bán hàng phổ biến
        btn_sale = getattr(self.view, 'btn_ban_hang', getattr(self.view, 'btn_nav_ban_hang', None))
        if btn_sale:
            btn_sale.clicked.connect(self.switch_to_sales)

        # 2. Chức năng trang Hàng hóa
        if hasattr(self.view, 'btn_them_moi'):
            self.view.btn_them_moi.clicked.connect(self.open_add_dialog)
        if hasattr(self.view, 'btn_xoa'):
            self.view.btn_xoa.clicked.connect(self.delete_product)
        if hasattr(self.view, 'btn_xuat_excel'):
            self.view.btn_xuat_excel.clicked.connect(self.export_excel)
        if hasattr(self.view, 'btn_nhap_kho'):
            self.view.btn_nhap_kho.clicked.connect(self.handle_import_stock)
        if hasattr(self.view, 'txt_tim_kiem'):
            self.view.txt_tim_kiem.textChanged.connect(self.search_products)
        if hasattr(self.view, 'table_hang_hoa'):
            self.view.table_hang_hoa.doubleClicked.connect(self.open_edit_dialog)

        # 3. Chức năng trang Bán hàng
        if hasattr(self.view, 'cbx_chon_sp'):
            self.view.cbx_chon_sp.currentIndexChanged.connect(self.update_sales_info)
        if hasattr(self.view, 'spin_so_luong_ban'):
            self.view.spin_so_luong_ban.valueChanged.connect(self.update_sales_info)
        if hasattr(self.view, 'btn_thanh_toan'):
            self.view.btn_thanh_toan.clicked.connect(self.handle_payment)

        # 4. Tự động load dữ liệu khi chuyển trang
        if self.stack:
            self.stack.currentChanged.connect(self.on_page_changed)

    def on_page_changed(self, index):
        if index == 0: self.load_products()
        elif index == 1: self.update_dashboard_stats()
        elif index == 2: self.setup_sales_page()

    def switch_to_dashboard(self):
        if self.stack: self.stack.setCurrentIndex(2)
        self.update_dashboard_stats()

    def switch_to_products(self):
        if self.stack: self.stack.setCurrentIndex(0)
        self.load_products()

    def switch_to_sales(self):
        if self.stack: self.stack.setCurrentIndex(1)
        self.setup_sales_page()

    # --- Các hàm logic giữ nguyên như cũ ---
    def load_products(self):
        rows = self.db.get_all_products()
        self.view.display_products(rows)

    def update_dashboard_stats(self):
        """Cập nhật toàn bộ Dashboard: Card, Bảng và Biểu đồ"""
        try:
            # 1. Lấy dữ liệu tổng hợp từ Database
            data = self.db.get_dashboard_data()
            print(f"📊 Dữ liệu lấy được: {data}") # Dòng này để Sơn kiểm tra lỗi ở Terminal

            # 2. Cập nhật 3 cái Card (Tổng SP, Tổng Giá Trị, Sắp hết hàng)
            stats = data.get("stats", (0, 0, 0))
            if hasattr(self.view, 'lbl_tong_sp'): 
                self.view.lbl_tong_sp.setText(str(stats[0]))
            if hasattr(self.view, 'lbl_tong_gia_tri'): 
                self.view.lbl_tong_gia_tri.setText(f"{stats[1]:,.0f} đ")
            if hasattr(self.view, 'lbl_sap_het_hang'): 
                self.view.lbl_sap_het_hang.setText(str(stats[2]))

            # 3. Cập nhật Bảng "Sắp hết hàng" (2 cột: Tên và Tồn)
            if hasattr(self.view, 'table_canh_bao'):
                self.view.table_canh_bao.setRowCount(0)
                low_list = data.get("low_list", [])
                for row_idx, row_data in enumerate(low_list):
                    self.view.table_canh_bao.insertRow(row_idx)
                    
                    # Lấy Tên (index 1) và Tồn (index 4) từ row_data của Database
                    item_ten = QTableWidgetItem(str(row_data[1]))
                    item_ton = QTableWidgetItem(str(row_data[2]))
                    
                    # Căn giữa và tô màu đỏ cho số lượng
                    item_ten.setTextAlignment(Qt.AlignCenter)
                    item_ton.setTextAlignment(Qt.AlignCenter)
                    item_ton.setForeground(Qt.red)
                    
                    self.view.table_canh_bao.setItem(row_idx, 1, item_ten)
                    self.view.table_canh_bao.setItem(row_idx, 0, item_ton)

            # 4. Vẽ lại biểu đồ tròn (QUAN TRỌNG: Không được để mất dòng này)
            chart_data = data.get("chart_data", [])
            if chart_data:
                self.create_pie_chart(chart_data)
            else:
                print("⚠️ Cảnh báo: Không có dữ liệu để vẽ biểu đồ!")

        except Exception as e:
            print(f"❌ Lỗi Dashboard: {e}")

    def create_pie_chart(self, chart_data):
        if not chart_data or not hasattr(self.view, 'chart_container'): return
        series = QPieSeries()
        for name, value in chart_data: series.append(name, value)
        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Cơ cấu tồn kho")
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        if self.view.chart_container.layout() is None: self.view.chart_container.setLayout(QVBoxLayout())
        layout = self.view.chart_container.layout()
        while layout.count():
            child = layout.takeAt(0)
            if child.widget(): child.widget().deleteLater()
        layout.addWidget(chart_view)

    def open_add_dialog(self):
        dialog = AddProductDialog(self.view)
        dialog.txt_ma_hang.setText(self.db.get_next_product_code())
        if dialog.exec_():
            if self.db.add_product(dialog.get_data()): self.load_products()

    def open_edit_dialog(self):
        row = self.view.table_hang_hoa.currentRow()
        if row < 0: return
        # Lấy data cũ (Sơn chú ý số cột 1,2,3,4,5 xem đúng thứ tự bảng của mình chưa nhé)
        ma = self.view.table_hang_hoa.item(row, 1).text()
        dialog = AddProductDialog(self.view)
        dialog.txt_ma_hang.setText(ma)
        dialog.txt_ma_hang.setReadOnly(True)
        if dialog.exec_():
            new_data = (dialog.txt_ten_hang.text(), dialog.spin_gia_von.value(), 
                        dialog.spin_gia_ban.value(), dialog.spin_ton_kho.value(), ma)
            if self.db.update_product(new_data): self.load_products()

    def delete_product(self):
        row = self.view.table_hang_hoa.currentRow()
        if row >= 0:
            pid = self.view.table_hang_hoa.item(row, 0).text()
            if QMessageBox.question(self.view, 'Xác nhận', "Xóa món này?") == QMessageBox.Yes:
                if self.db.delete_product(pid): self.load_products()

    def handle_import_stock(self):
        row = self.view.table_hang_hoa.currentRow()
        if row >= 0:
            ma = self.view.table_hang_hoa.item(row, 1).text()
            num, ok = QInputDialog.getInt(self.view, "Nhập kho", "Số lượng thêm:", 1, 1)
            if ok and self.db.import_stock(ma, num): self.load_products()

    def export_excel(self):
        path, _ = QFileDialog.getSaveFileName(self.view, "Xuất Excel", "Bao_cao.xlsx", "Excel Files (*.xlsx)")
        if path:
            with sqlite3.connect(self.db.db_path) as conn:
                df = pd.read_sql_query("SELECT ma_hang, ten_hang, gia_von, gia_ban, ton_kho FROM HangHoa", conn)
                df.to_excel(path, index=False)
                QMessageBox.information(self.view, "Xong", "Đã xuất file!")

    def setup_sales_page(self):
        if not hasattr(self.view, 'cbx_chon_sp'): return
        self.view.cbx_chon_sp.clear()
        try:
            with sqlite3.connect(self.db.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT ma_hang, ten_hang, gia_ban FROM HangHoa WHERE ton_kho > 0")
                for sp in cursor.fetchall():
                    self.view.cbx_chon_sp.addItem(f"{sp[0]} - {sp[1]}", sp)
            self.update_sales_info()
        except: pass

    def update_sales_info(self):
        if not hasattr(self.view, 'cbx_chon_sp'): return
        data = self.view.cbx_chon_sp.currentData()
        if data:
            tong = data[2] * self.view.spin_so_luong_ban.value()
            self.view.lbl_gia_ban.setText(f"Giá: {data[2]:,.0f} đ")
            self.view.lbl_tong_tien.setText(f"TỔNG: {tong:,.0f} đ")

    def handle_payment(self):
        data = self.view.cbx_chon_sp.currentData()
        if not data: return
        success, msg = self.db.export_stock(data[0], self.view.spin_so_luong_ban.value())
        if success:
            QMessageBox.information(self.view, "Xong", "Đã thanh toán!")
            self.setup_sales_page()
        else:
            QMessageBox.warning(self.view, "Lỗi", msg)
    def search_products(self):
        """Xử lý tìm kiếm sản phẩm khi người dùng gõ vào ô txt_tim_kiem"""
        if hasattr(self.view, 'txt_tim_kiem'):
            keyword = self.view.txt_tim_kiem.text().strip()
            try:
                # Gọi hàm tìm kiếm từ Database Manager
                rows = self.db.search_products(keyword)
                # Hiển thị kết quả lên bảng
                self.view.display_products(rows)
            except Exception as e:
                print(f"Lỗi tìm kiếm: {e}")