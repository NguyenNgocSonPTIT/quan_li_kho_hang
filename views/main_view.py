import os
from PyQt5.QtWidgets import QMainWindow, QTableWidgetItem, QHeaderView, QMessageBox
from PyQt5 import uic

class MainView(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Load file UI an toàn
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ui_path = os.path.join(base_dir, 'ui', 'main_window.ui')
        
        try:
            uic.loadUi(ui_path, self)
        except Exception as e:
            QMessageBox.critical(self, "Lỗi UI", f"Không tìm thấy file:\n{ui_path}")
            return
            
        self.setWindowTitle("Hệ thống Quản lý Kho Hàng - PTIT")
        
        if hasattr(self, 'table_hang_hoa'):
            self.table_hang_hoa.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def display_products(self, rows):
        """Hàm nhận dữ liệu từ Controller và in ra bảng"""
        if not hasattr(self, 'table_hang_hoa'): return
        
        self.table_hang_hoa.setRowCount(0)
        self.table_hang_hoa.setRowCount(len(rows))
        
        for row_idx, row_data in enumerate(rows):
            for col_idx, col_data in enumerate(row_data):
                self.table_hang_hoa.setItem(row_idx, col_idx, QTableWidgetItem(str(col_data)))