# BFS Maze & Hanoi Demo
## Chạy
Cần Python 3.9 trở lên, không cần cài thư viện ngoài.
```bash
python main.py
```
Mở http://127.0.0.1:8000

## Thành phần
- `main.py`: máy chủ local, BFS, Random walk, ghi CSV.
- `static/index.html`: giao diện HTML/CSS/JavaScript.
- `data/mazes_100.json`: 100 mẫu mê cung kích thước 15x21.
- `data/hanoi_graph.json`: đồ thị địa điểm Hà Nội minh họa.
- `results.csv`: tự tạo khi lưu kết quả.

## Lưu ý thuật toán
BFS bảo đảm đường đi có ít cạnh nhất trong đồ thị không trọng số, không mặc định là ít km hoặc ít phút nhất. Đèn đỏ trong bản demo được đánh dấu nhưng chưa cộng thời gian chờ. Đồ thị Hà Nội là mô hình học thuật minh họa, không phải dữ liệu đường phố/GPS/giao thông trực tiếp. Muốn tối ưu theo km/phút, cần gán trọng số cạnh và dùng Dijkstra hoặc A*.

Random baseline chọn ngẫu nhiên một đỉnh chưa thăm, không quay lại đỉnh vừa đi; nếu hết lựa chọn thì dừng. Đây là baseline đơn giản, không phải thuật toán tối ưu.
