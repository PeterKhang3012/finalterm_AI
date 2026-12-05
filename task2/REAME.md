# Task 2 – Tank Battle AI

## 1. Giới thiệu

Tank Battle là trò chơi đối kháng giữa hai xe tăng, được phát triển bằng Python và PyGame, sử dụng bốn thuật toán tìm kiếm:

- Minimax.
- Alpha-Beta Pruning.
- Heuristic Minimax.
- Heuristic Alpha-Beta Pruning.

Trò chơi hỗ trợ lựa chọn thuật toán, điều chỉnh độ sâu tìm kiếm, theo dõi trạng thái trận đấu và tích hợp thuật toán AI bên ngoài.

## 2. Công nghệ sử dụng

- Python 3.13.15.
- PyGame 2.6.1.
- Pytest 9.2.0.
- Lập trình hướng đối tượng (OOP).

## 3. Cấu trúc thư mục

```
task2/
├── agents/
├── assets/
├── core/
├── external_agents/
├── tests/
├── ui/
├── game_controller.py
├── main.py
├── REAME.md
└── requirement.txt
```

- `agents/`: Các thuật toán tìm kiếm và hàm đánh giá.
- `assets/`: Tài nguyên đồ họa của trò chơi.
- `core/`: Trạng thái, luật chơi và Game Engine.
- `external_agents/`: Tích hợp thuật toán AI bên ngoài.
- `tests/`: Bộ kiểm thử chương trình.
- `ui/`: Giao diện và xử lý đồ họa PyGame.
- `game_controller.py`: Điều phối trận đấu.
- `main.py`: Khởi động chương trình.
- `requirement.txt`: Danh sách thư viện phụ thuộc.

## 4. Cài đặt và chạy chương trình

Giải nén file ZIP và mở Terminal tại thư mục `task2/`.

### Windows

```powershell
python -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r requirement.txt
& ./.venv/Scripts/python.exe -B main.py
```

### macOS và Linux

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirement.txt
./.venv/bin/python -B main.py
```

Chương trình đã được kiểm thử trên Windows. Môi trường macOS Ventura 13.7.8 Intel Core i5 chưa được kiểm thử trực tiếp.

## 5. Hướng dẫn sử dụng

- Chọn thuật toán AI cho Player 1 và Player 2.
- Chọn độ sâu tìm kiếm cho mỗi thuật toán.
- **Start:** Bắt đầu trận đấu.
- **Pause:** Tạm dừng trận đấu.
- **Resume:** Tiếp tục trận đấu.
- **Restart:** Quay về màn hình thiết lập.
- **Quit:** Thoát chương trình.

Giữ nguyên thư mục `assets/` để chương trình tải được tài nguyên đồ họa.

## 6. Kiểm thử

### Windows

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
& ./.venv/Scripts/python.exe -B -m pytest -q -p no:cacheprovider -rx
```

### macOS và Linux

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 ./.venv/bin/python -B -m pytest -q -p no:cacheprovider -rx
```

Kết quả kiểm thử trên Windows: 148/148 test đạt.

## 7. Tích hợp thuật toán AI bên ngoài

Đặt mô-đun Python đã được kiểm tra và tin cậy vào thư mục `external_agents/`.

Mỗi mô-đun cần:

- Cung cấp hàm `create_agent(player_id)` trả về một đối tượng mới thuộc lớp con của `BaseAgent`.
- Triển khai phương thức `get_action(self, state)`.
- Nhận trạng thái `GameState` và trả về hành động hợp lệ thuộc `core.constants.Action`.
- Sử dụng `GameEngine.get_legal_actions(state, self.player_id)` để lấy danh sách hành động hợp lệ.

Tên mô-đun phải là định danh Python hợp lệ và không bắt đầu bằng dấu gạch dưới.

Có thể tham khảo mô-đun mẫu `external_agents/sentry.py`.

Chạy chương trình với Sentry trên Windows:

```powershell
& ./.venv/Scripts/python.exe -B main.py --approve-agent sentry
```

Đối với mô-đun `team_a.py`, sử dụng tham số `--approve-agent team_a`.

Sau khi chạy, chọn AI bên ngoài tại vị trí Player 1 hoặc Player 2 và bấm Start.

Lưu ý: Mô-đun bên ngoài chạy trong cùng tiến trình với trò chơi. Chỉ tích hợp mã nguồn đã được kiểm tra và tin cậy. Cơ chế tích hợp đã được kiểm thử bằng Sentry.

## 8. Tích hợp vào đồ án nhóm

Chép toàn bộ thư mục `task2/` vào thư mục `source/` chung của nhóm và giữ nguyên cấu trúc.

Tài liệu kỹ thuật, mã thực nghiệm và kết quả đo được lưu trong bộ bàn giao đầy đủ để phục vụ báo cáo.

