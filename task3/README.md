
# Cách chạy Kakuro (Task 3)

Chương trình dùng Python 3.11 và Tkinter. Bạn không cần cài thêm thư viện bằng `pip`. Chạy các lệnh dưới đây từ thư mục gốc `finalterm_AI`.

## Windows

1. Cài Python 3.11. Trong bộ cài, chọn **Add python.exe to PATH** và giữ tùy chọn **tcl/tk and IDLE**. [Hướng dẫn cài đặt](https://docs.python.org/3.11/using/windows.html)
2. Mở PowerShell, vào thư mục `task3` và kiểm tra Tkinter. Đóng cửa sổ thử nghiệm khi nó hiện lên.

   ```powershell
   cd task3
   python -m tkinter
   ```

3. Mở giao diện Kakuro.

   ```powershell
   python -B kokuro_game.py
   ```

   Để in lời giải và thống kê trong PowerShell, chạy `python -X utf8 -B kokuro_game.py --solve`.

## macOS 13.7.8 (Ventura) — Intel Core i5

1. Nếu máy chưa có Python 3.11 kèm Tkinter, tải và mở bộ cài **macOS 64-bit universal2 installer** (.pkg) của Python 3.11.9. Bộ cài hỗ trợ Intel 64 bit (`x86_64`) và có sẵn Tkinter. [Trang tải Python 3.11.9](https://www.python.org/downloads/release/python-3119/#files)
2. Mở lại Terminal tại thư mục gốc `finalterm_AI`, vào `task3` và kiểm tra Python cùng Tkinter. Lệnh `--version` hiển thị `Python 3.11.x`. Đóng cửa sổ thử nghiệm Tkinter trước khi chạy tiếp.

   ```bash
   cd task3
   python3.11 --version
   python3.11 -m tkinter
   ```

3. Mở giao diện Kakuro.

   ```bash
   python3.11 -B kokuro_game.py
   ```

4. Để in lời giải và thống kê ngay trong Terminal, chạy lệnh sau.

   ```bash
   python3.11 -B kokuro_game.py --solve
   ```
