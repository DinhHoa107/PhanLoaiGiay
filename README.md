#Cách làm 

##xác định đầu ra đầu vào :

###Đầu vào: Hình ảnh chứa đối tượng giày dép chuẩn định dạng hình ảnh tĩnh. Dữ liệu ảnh được hệ thống tiền xử lý tự động và nội suy về kích thước chuẩn 224x224 pixel trước khi đưa vào mô hình phân tích.
###Đầu ra: Nhãn phân loại giày thuộc một trong năm danh mục chuẩn gồm Ballet Flat, Boat, Brogue, Clog, Sneaker kèm theo chỉ số độ tin cậy đo bằng phần trăm. Dữ liệu kết quả được lưu trữ tự động thành bản ghi mới trong hệ quản trị cơ sở dữ liệu và đồng bộ hiển thị lên bảng dữ liệu cùng biểu đồ tỷ lệ thống kê
###sử dụng công nghệ: 
AI/Deep Learning: TensorFlow, Keras, NumPy, Pillow (PIL).
Backend: Python, Flask.
Cơ sở dữ liệu: Microsoft SQL Server .
Frontend: HTML5, CSS, Chart.js.
Deploy/Network: Cloudflare Tunnel .

#B2: cấu hình DB 
SERVER_NAME = r'TEN_MAY_TINH_CUA_BAN\SQLEXPRESS' 
DATABASE_NAME = 'PhanLoaiGiayDB'
cấu hình đăng nhập bằng db local, tạo 1 db tên là PhanLoaiGiayDB, khi chạy chương trình kết nối vào nó tự tạo các bảng

#B3: đưa ra ngoài theo Cloudflare Tunnel:
tải Cloudflare Tunnel, chạy teminal trongg pycharm .\cloudflared.exe tunnel --url [http://127.0.0.1:5000](http://127.0.0.1:5000)
Hệ thống sẽ cung cấp một liên kết truy cập công khai định dạng trycloudflare.com 



