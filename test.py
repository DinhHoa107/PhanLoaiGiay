import os
import pyodbc
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from PIL import Image
import numpy as np
import tensorflow as tf

app = Flask(__name__)
# Cấu hình thư mục lưu ảnh upload
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ==========================================
# CẤU HÌNH SQL SERVER (DỰA TRÊN ẢNH CỦA BẠN)
# ==========================================
SERVER_NAME = r'DESKTOP-03HPPQ8\VITHANHVAN'
DATABASE_NAME = 'PhanLoaiGiayDB'

# Chuỗi kết nối dùng Windows Authentication (Trusted_Connection=yes)
CONN_STR = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SERVER_NAME};DATABASE={DATABASE_NAME};Trusted_Connection=yes;'


def get_db_connection():
    return pyodbc.connect(CONN_STR)


# ==========================================
# 1. CẤU HÌNH & NẠP MODEL AI
# ==========================================
MODEL_PATH = 'phan_loaigiay_model.h5'
CLASS_NAMES = ['Ballet Flat', 'Boat', 'Brogue', 'Clog', 'Sneaker']
IMG_SIZE = (224, 224)
CONFIDENCE_THRESHOLD = 80.0


class SafeLayer(tf.keras.layers.Layer):
    def __init__(self, **kwargs): super().__init__(**kwargs)

    def call(self, inputs): return inputs

    def __call__(self, *args, **kwargs):
        new_args = [tf.convert_to_tensor(arg, dtype=tf.float32) if isinstance(arg, (int, float)) else arg for arg in
                    args]
        return super().__call__(*new_args, **kwargs)


class FixDivide(SafeLayer):
    def call(self, x, y=None): return tf.math.divide(x, y) if y is not None else x


class FixSubtract(SafeLayer):
    def call(self, x, y=None): return tf.math.subtract(x, y) if y is not None else x


# Nạp model
try:
    with tf.keras.utils.custom_object_scope({'TrueDivide': FixDivide, 'Subtract': FixSubtract}):
        model = tf.keras.models.load_model(MODEL_PATH, compile=False)
    print("✅ NẠP MODEL THÀNH CÔNG!")
except Exception as e:
    print(f"❌ Lỗi nạp model: {e}")
    model = None


# ==========================================
# 2. KHỞI TẠO BẢNG TRONG SQL SERVER
# ==========================================
def init_db():
    try:
        conn = get_db_connection()
        c = conn.cursor()
        # Tạo bảng nếu chưa tồn tại (Dùng cú pháp của SQL Server)
        c.execute('''
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='history' and xtype='U')
            CREATE TABLE history (
                id INT IDENTITY(1,1) PRIMARY KEY,
                thoigian NVARCHAR(50),
                ten_anh NVARCHAR(255),
                ket_qua NVARCHAR(100),
                do_tin_cay FLOAT
            )
        ''')
        conn.commit()
        conn.close()
        print("✅ KẾT NỐI VÀ TẠO BẢNG SQL SERVER THÀNH CÔNG!")
    except Exception as e:
        print(f"❌ LỖI KẾT NỐI SQL SERVER: {e}")


init_db()


# ==========================================
# 3. HÀM DỰ ĐOÁN ẢNH
# ==========================================
def predict_image(image_path):
    try:
        img = Image.open(image_path).convert('RGB').resize(IMG_SIZE)
        img_array = np.array(img, dtype=np.float32)
        img_array = np.expand_dims(img_array, axis=0)

        predictions = model.predict(img_array)[0]
        idx = np.argmax(predictions)
        label = CLASS_NAMES[idx]
        conf = np.max(predictions) * 100

        if conf < CONFIDENCE_THRESHOLD:
            return "Không phải giày (Hoặc không rõ)", conf
        return label, conf
    except Exception as e:
        return f"Lỗi: {e}", 0.0


# ==========================================
# 4. ĐỊNH TUYẾN TRANG WEB
# ==========================================
@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    image_url = None

    conn = get_db_connection()
    c = conn.cursor()

    if request.method == 'POST':
        if 'file' not in request.files: return redirect(request.url)
        file = request.files['file']

        if file and file.filename != '':
            filename = file.filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Phân tích ảnh
            label, conf = predict_image(filepath)

            # Lưu vào SQL Server
            thoigian = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("INSERT INTO history (thoigian, ten_anh, ket_qua, do_tin_cay) VALUES (?, ?, ?, ?)",
                      (thoigian, filename, label, round(conf, 2)))
            conn.commit()

            result = f"{label} ({conf:.2f}%)"
            image_url = '/' + filepath.replace('\\', '/')

    # 1. Lấy dữ liệu cho BẢNG (10 dòng mới nhất - SQL Server dùng TOP)
    c.execute("SELECT TOP 10 * FROM history ORDER BY id DESC")
    history = c.fetchall()

    # 2. Lấy dữ liệu cho BIỂU ĐỒ (Thống kê đếm số lượng từng loại)
    c.execute("SELECT ket_qua, COUNT(*) FROM history GROUP BY ket_qua")
    stats = c.fetchall()
    conn.close()

    # Tách dữ liệu thành 2 mảng để vẽ biểu đồ
    chart_labels = [row[0] for row in stats]
    chart_data = [row[1] for row in stats]

    return render_template('index.html', result=result, image_url=image_url, history=history, chart_labels=chart_labels,
                           chart_data=chart_data)


if __name__ == '__main__':
    app.run(debug=True, port=5000)