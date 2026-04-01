import sys
from PyQt5.QtWidgets import QApplication
from controllers.main_controller import MainController

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    style_sheet = """
    /* Màu nền chính cho toàn bộ App */
    QMainWindow {
        background-color: #f5f6fa;
    }

    /* Làm đẹp các nút bấm ở thanh Sidebar bên trái */
    QPushButton {
        background-color: #2f3640;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px;
        font-size: 14px;
        font-weight: bold;
        text-align: left;
    }

    QPushButton:hover {
        background-color: #718093;
    }

    /* Nút bấm quan trọng (ví dụ nút Thêm mới, Nhập kho) */
    #btn_them_moi, #btn_nhap_kho, #btn_xuat_excel {
        background-color: #44bd32;
    }
    #btn_them_moi:hover, #btn_nhap_kho:hover, #btn_xuat_excel:hover {
        background-color: #4cd137;
    }

    /* Nút Xóa thì cho màu đỏ cảnh báo */
    #btn_xoa {
        background-color: #e84118;
    }

    /* Làm đẹp bảng dữ liệu (TableWidget) */
    QTableWidget {
        background-color: white;
        border-radius: 10px;
        gridline-color: #dcdde1;
        font-size: 13px;
    }
    QHeaderView::section {
        background-color: #dcdde1;
        padding: 6px;
        border: none;
        font-weight: bold;
    }

    /* Làm đẹp các ô nhập liệu */
    QLineEdit, QSpinBox, QDoubleSpinBox {
        border: 2px solid #dcdde1;
        border-radius: 5px;
        padding: 5px;
    }
    QLineEdit:focus {
        border: 2px solid #353b48;
    }
    """

    # Áp dụng Style cho toàn bộ App - Chỗ này Sơn sửa lại cho đúng nhé
    app.setStyleSheet(style_sheet)
    
    # Khởi tạo Controller chính
    controller = MainController()
    controller.view.show()
    
    sys.exit(app.exec_())