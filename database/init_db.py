import sqlite3
import os

def create_database():
    # Lùi 1 cấp từ thư mục database ra thư mục gốc
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_dir = os.path.join(base_dir, 'database')
    db_path = os.path.join(db_dir, 'quan_li_kho.db')

    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''CREATE TABLE IF NOT EXISTS DanhMuc (id INTEGER PRIMARY KEY AUTOINCREMENT, ten_danh_muc TEXT NOT NULL, ghi_chu TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS HangHoa (id INTEGER PRIMARY KEY AUTOINCREMENT, ma_hang TEXT UNIQUE NOT NULL, ten_hang TEXT NOT NULL, danh_muc_id INTEGER, gia_von REAL DEFAULT 0, gia_ban REAL DEFAULT 0, ton_kho INTEGER DEFAULT 0, trang_thai INTEGER DEFAULT 1, FOREIGN KEY (danh_muc_id) REFERENCES DanhMuc (id))''')

    try:
        cursor.execute("INSERT INTO DanhMuc (ten_danh_muc) VALUES ('Đồ điện tử'), ('Đồ gia dụng')")
        cursor.execute("INSERT INTO HangHoa (ma_hang, ten_hang, danh_muc_id, gia_von, gia_ban, ton_kho) VALUES ('SP001', 'Bàn phím cơ', 1, 500000, 800000, 15), ('SP002', 'Chuột không dây', 1, 150000, 250000, 30)")
        conn.commit()
        print(f"✅ Đã tạo Database tại: {db_path}")
    except sqlite3.IntegrityError:
        print("✅ Database đã có sẵn dữ liệu mẫu!")
    conn.close()

if __name__ == '__main__':
    create_database()