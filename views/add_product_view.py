import os
from PyQt5.QtWidgets import QDialog, QMessageBox
from PyQt5 import uic

class AddProductDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Đường dẫn file UI
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ui_path = os.path.join(base_dir, 'ui', 'add_product_dialog.ui')
        uic.loadUi(ui_path, self)
        
        self.setWindowTitle("Thêm hàng hóa mới")

    def get_data(self):
        """Gom tất cả dữ liệu người dùng đã nhập vào 1 bộ (tuple)"""
        return (
            self.txt_ma_hang.text().strip(),
            self.txt_ten_hang.text().strip(),
            self.spin_gia_von.value(),
            self.spin_gia_ban.value(),
            self.spin_ton_kho.value()
        )