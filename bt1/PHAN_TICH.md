# Phân tích và Thiết kế — Viettel Post Waiting Line CLI

## 1. Tổng quan kiến trúc và cấu trúc dữ liệu

Hệ thống thay thế hàng chờ cũ (dùng `list` Python với `pop(0)` tốn $O(n)$ mỗi lần gọi khách) bằng **danh sách liên kết đơn (Singly Linked List)** quản lý đồng thời 2 con trỏ `head` và `tail`:

- `Node(value, next)`: lưu một số thứ tự khách hàng (`VP001`, `VP002`, ...) và con trỏ `next` tới nút kế tiếp.
- `WaitingLine`:
  - `head`: trỏ tới khách đứng đầu hàng (người tiếp theo được gọi).
  - `tail`: trỏ tới khách đứng cuối hàng (nơi nối khách mới lấy số).
  - `count`: số lượng khách hiện đang chờ trong hàng (`O(1)` khi đọc `len(line)`).
  - `issued_count`: tổng số lượt đã cấp từ đầu ca (chỉ tăng, không bao giờ giảm hay tái sử dụng số cũ).

Tách bạch trách nhiệm giữa 2 module:
- `hang_cho.py`: toàn bộ logic dữ liệu và nghiệp vụ (`Node`, `to_text`, `normalize_ticket`, `WaitingLine`, `make_line`), tuyệt đối **không** gọi `input()` hay `print()`.
- `main.py`: vòng lặp menu CLI, đọc dữ liệu người dùng, bắt ngoại lệ (`IndexError`, `EOFError`, `KeyboardInterrupt`) và in thông báo đúng yêu cầu.

---

## 2. Phân tích Input / Output của từng chức năng (thường và các bẫy)

| Chức năng | Input | Trường hợp thường (Output) | Xử lý bẫy / ngoại lệ (Output) |
| :--- | :--- | :--- | :--- |
| **1. Xem hàng chờ** | Chọn `1` | In chuỗi `to_text()` (ví dụ `VP001 -> VP002 -> VP003 -> VP004 -> None`) và dòng `Đang chờ: 4 khách` | Khi hàng trống: in `None` và `Đang chờ: 0 khách` |
| **2. Lấy số** | Chọn `2` | Tăng `issued_count`, cấp số `VP{issued_count:03d}` vào `tail`, in `Đã cấp số VP005. Phía trước có 3 khách.` | **Sau Bẫy 1** (khách cuối bỏ về): `tail` đã được lùi đúng nên khách mới vẫn gắn vào cuối hàng.<br>**Sau Bẫy 2** (hàng từng rỗng): gắn cả `head = tail = new_node`, số thứ tự tiếp tục tăng không reset về `VP001`, in `Phía trước có 0 khách.` |
| **3. Gọi khách tiếp theo** | Chọn `3` | Gọi `remove_first()`, in `Mời khách số VP001 đến quầy.` | **Bẫy 2** (gọi khách cuối cùng): đưa cả `head` và `tail` về `None`.<br>**Bẫy 3** (hàng trống): `remove_first()` ném `IndexError("danh sách rỗng, không có phần tử để lấy")`; `main.py` bắt lỗi và in `Không còn khách trong hàng chờ.`, chương trình không dừng. |
| **4. Tra vị trí** | Chọn `4`, nhập `Số thứ tự` | Chuẩn hóa `strip().upper()` (nhận cả chữ thường `vp003` -> `VP003`), tìm vị trí đếm từ 1, in `VP003 đang ở vị trí 2, còn 1 khách phía trước.` | **Bẫy 4**:<br>- Sai dạng (rỗng, `123`, `VP03`, `abc`): `Số thứ tự không hợp lệ. Vui lòng nhập theo dạng VP001.`<br>- Đúng dạng nhưng không có trong hàng (`VP999`): `Không tìm thấy khách số VP999 trong hàng chờ.` |
| **5. Khách bỏ về** | Chọn `5`, nhập `Số thứ tự` | Chuẩn hóa số thứ tự, gọi `remove(ticket)`. Nếu có: in `Khách số VP005 đã rời khỏi hàng chờ.` | **Bẫy 1** (xóa đúng `tail`): lùi `tail = prev_node` (hoặc `None` nếu chỉ có 1 nút).<br>**Bẫy 4**: sai dạng in `Số thứ tự không hợp lệ. Vui lòng nhập theo dạng VP001.`; không có trong hàng in `Không tìm thấy khách số VP099 trong hàng chờ.` |
| **6. Thoát** | Chọn `6` | In `Cảm ơn bạn đã sử dụng hệ thống. Tạm biệt!` và kết thúc vòng lặp | Nếu gặp `EOFError` / `KeyboardInterrupt`: in lời chào tạm biệt và thoát an toàn |
| **Menu sai** | Nhập khác `1`–`6` (vd: `0`, `9`, `abc`, rỗng) | — | **Bẫy 4**: in `Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6.` và hiện lại menu |

---

## 3. Luồng chương trình (Mã giả)

### 3.1. Vòng lặp chính (`main.py`)

```text
KHỞI TẠO waiting_line = make_line()   // sẵn VP001 -> VP002 -> VP003 -> VP004

LẶP VÔ HẠN:
    IN menu 1..6
    ĐỌC choice (nếu EOF/Ctrl+C -> IN tạm biệt và THOÁT)
    NẾU choice == "1":
        IN waiting_line.to_text()
        IN "Đang chờ: " + len(waiting_line) + " khách"
    NẾU choice == "2":
        ticket = waiting_line.take_number()
        IN "Đã cấp số " + ticket + ". Phía trước có " + (len(waiting_line) - 1) + " khách."
    NẾU choice == "3":
        THỬ:
            ticket = waiting_line.remove_first()
            IN "Mời khách số " + ticket + " đến quầy."
        BẮT IndexError:
            IN "Không còn khách trong hàng chờ."
    NẾU choice == "4":
        ticket = normalize_ticket(ĐỌC "Số thứ tự: ")
        NẾU ticket là None:
            IN "Số thứ tự không hợp lệ. Vui lòng nhập theo dạng VP001."
        NGƯỢC LẠI:
            pos = waiting_line.find_position(ticket)
            NẾU pos == -1:
                IN "Không tìm thấy khách số " + ticket + " trong hàng chờ."
            NGƯỢC LẠI:
                IN ticket + " đang ở vị trí " + pos + ", còn " + (pos - 1) + " khách phía trước."
    NẾU choice == "5":
        ticket = normalize_ticket(ĐỌC "Số thứ tự: ")
        NẾU ticket là None:
            IN "Số thứ tự không hợp lệ. Vui lòng nhập theo dạng VP001."
        NGƯỢC LẠI NẾU waiting_line.remove(ticket) là True:
            IN "Khách số " + ticket + " đã rời khỏi hàng chờ."
        NGƯỢC LẠI:
            IN "Không tìm thấy khách số " + ticket + " trong hàng chờ."
    NẾU choice == "6":
        IN "Cảm ơn bạn đã sử dụng hệ thống. Tạm biệt!"
        THOÁT VÒNG LẶP
    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6."
```

### 3.2. Thuật toán lõi `remove_first()` và `remove(ticket)`

```text
HÀM remove_first():
    NẾU head == None:
        NÉM IndexError("danh sách rỗng, không có phần tử để lấy")
    value = head.value
    head = head.next
    NẾU head == None:
        tail = None          // Danh sách vừa trở nên rỗng
    count = count - 1
    TRẢ VỀ value

HÀM remove(ticket):
    target = normalize_ticket(ticket)
    NẾU target == None HOẶC head == None:
        TRẢ VỀ False
    NẾU head.value == target:
        head = head.next
        NẾU head == None:
            tail = None      // Danh sách chỉ có 1 nút
        count = count - 1
        TRẢ VỀ True
    prev = head
    curr = head.next
    TRONG KHI curr != None:
        NẾU curr.value == target:
            prev.next = curr.next
            NẾU curr == tail:
                tail = prev  // Lùi tail khi xóa khách cuối (Bẫy 1)
            count = count - 1
            TRẢ VỀ True
        prev = curr
        curr = curr.next
    TRẢ VỀ False
```

---

## 4. Sơ đồ trạng thái `head`, `tail` và các node qua từng thao tác

### Bước 0 — Khởi tạo `make_line()` (`count = 4`, `issued_count = 4`)

```text
head                                        tail
  |                                           |
  v                                           v
[VP001] -> [VP002] -> [VP003] -> [VP004] -> None
```

### Bước 1 — Chọn `3`: Gọi khách tiếp theo (`VP001`) (`count = 3`, `issued_count = 4`)

`head` dịch sang `head.next` (`VP002`), nút `VP001` tách khỏi hàng trong $O(1)$:

```text
head                             tail
  |                                |
  v                                v
[VP002] -> [VP003] -> [VP004] -> None
```

### Bước 2 — Chọn `2`: Lấy số mới (`VP005`) (`count = 4`, `issued_count = 5`)

Tạo nút `[VP005]`, nối `tail.next = [VP005]`, rồi cập nhật `tail = [VP005]` trong $O(1)$:

```text
head                                        tail
  |                                           |
  v                                           v
[VP002] -> [VP003] -> [VP004] -> [VP005] -> None
```

### Bước 3 — Chọn `4`: Tra vị trí `vp003` (`count = 4`, `issued_count = 5`)

Chuẩn hóa `vp003` -> `VP003`. Duyệt từ `head`:
- Vị trí 1: `VP002` (chưa khớp)
- Vị trí 2: `VP003` (khớp -> trả về `2`, phía trước còn `2 - 1 = 1` khách).
Cấu trúc danh sách không đổi.

### Bước 4 — Chọn `5`: Khách cuối `VP005` bỏ về (Bẫy 1) (`count = 3`, `issued_count = 5`)

Khi duyệt đến `curr = [VP005]` (`prev = [VP004]`):
- Gán `prev.next = None`
- Vì `curr is tail`, bắt buộc lùi `tail = prev` (`[VP004]`).

```text
head                             tail
  |                                |
  v                                v
[VP002] -> [VP003] -> [VP004] -> None
```

> Nếu quên lùi `tail`, `tail` vẫn trỏ tới nút `[VP005]` đã bị tách khỏi danh sách. Lần cấp số `VP006` tiếp theo sẽ nối vào sau `[VP005]` và **biến mất khỏi hàng chờ** khi duyệt từ `head`.

### Bước 5 — Chọn `2`: Lấy số mới (`VP006`) sau khi khách cuối bỏ về (`count = 4`, `issued_count = 6`)

Do `tail` đang trỏ đúng `[VP004]`, nút `[VP006]` được nối đúng vào cuối hàng (và số `VP005` không bị dùng lại):

```text
head                                        tail
  |                                           |
  v                                           v
[VP002] -> [VP003] -> [VP004] -> [VP006] -> None
```

### Bước 6 — Gọi hết khách đến khi rỗng (Bẫy 2) rồi lấy số mới (`VP007`)

Sau khi gọi lần lượt `VP002`, `VP003`, `VP004`, `VP006`:
```text
head = None
tail = None
count = 0, issued_count = 6
```
Nếu gọi thêm (Bẫy 3): `remove_first()` ném `IndexError("danh sách rỗng, không có phần tử để lấy")`, `main.py` in `Không còn khách trong hàng chờ.`.

Sau đó chọn `2` (Lấy số mới `VP007`):
```text
head, tail
    |
    v
 [VP007] -> None      (count = 1, issued_count = 7)
```

---

## 5. Bảng trường hợp biên của `remove_first` và `remove`

### 5.1. Bảng trường hợp biên của `remove_first()`

| Trường hợp | Trạng thái trước | `head` sau | `tail` sau | `count` sau | Kết quả mong đợi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Danh sách rỗng** | `None` (`count = 0`) | `None` | `None` | `0` | Ném `IndexError("danh sách rỗng, không có phần tử để lấy")` |
| **Một node** | `VP001 -> None` (`count = 1`) | `None` | `None` | `0` | Trả về `"VP001"` (cả `head` và `tail` về `None`) |
| **Nhiều node** | `VP001 -> VP002 -> VP003 -> None` (`count = 3`) | `VP002` | `VP003` | `2` | Trả về `"VP001"` (`tail` giữ nguyên) |

### 5.2. Bảng trường hợp biên của `remove(ticket)`

| Trường hợp | Trạng thái trước | Tham số | `head` sau | `tail` sau | `count` sau | Kết quả mong đợi |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Rỗng** | `None` (`count = 0`) | `"VP001"` | `None` | `None` | `0` | Trả về `False` |
| **Một node (trúng)** | `VP001 -> None` (`count = 1`) | `"vp001"` | `None` | `None` | `0` | Trả về `True` (cả `head` và `tail` về `None`) |
| **Một node (không có)** | `VP001 -> None` (`count = 1`) | `"VP002"` | `VP001` | `VP001` | `1` | Trả về `False` |
| **Trúng `head`** | `VP001 -> VP002 -> VP003 -> None` | `"VP001"` | `VP002` | `VP003` | `2` | Trả về `True` (`head` tiến 1 bước, `tail` giữ nguyên) |
| **Trúng giữa** | `VP001 -> VP002 -> VP003 -> None` | `"VP002"` | `VP001` | `VP003` | `2` | Trả về `True` (`VP001.next` trỏ tới `VP003`) |
| **Trúng `tail`** | `VP001 -> VP002 -> VP003 -> None` | `"VP003"` | `VP001` | `VP002` | `2` | Trả về `True` (`tail` lùi về `VP002`, `VP002.next = None`) |
| **Không có / sai dạng** | `VP001 -> VP002 -> None` | `"VP999"` / `"abc"` | `VP001` | `VP002` | `2` | Trả về `False`, danh sách không thay đổi |

---

## 6. Phân tích độ phức tạp Big-O

Gọi $n$ là số khách hiện đang chờ trong hàng (`len(line)`).

| Phương thức | Độ phức tạp thời gian | Độ phức tạp không gian phụ | Giải thích |
| :--- | :---: | :---: | :--- |
| `__len__()` | $O(1)$ | $O(1)$ | Đọc trực tiếp thuộc tính `self.count` |
| `is_empty()` | $O(1)$ | $O(1)$ | Kiểm tra `self.head is None` |
| `add_last(ticket)` | $O(1)$ | $O(1)$ | Nhờ có con trỏ `tail`, nối trực tiếp vào cuối hàng không cần duyệt |
| `take_number()` | $O(1)$ | $O(1)$ | Tăng `issued_count`, định dạng chuỗi và gọi `add_last()` |
| `remove_first()` | $O(1)$ | $O(1)$ | Lấy tại `head` và dịch `head = head.next` (cải thiện từ $O(n)$ của `list.pop(0)`) |
| `find_position(ticket)` | $O(n)$ | $O(1)$ | Duyệt tuyến tính từ `head` đến tối đa $n$ nút |
| `remove(ticket)` | $O(n)$ (tốt nhất $O(1)$ ở `head`) | $O(1)$ | Cần tìm nút `prev` liền trước nút cần xóa; xấu nhất duyệt hết $n$ nút (khi xóa `tail` hoặc không thấy) |
| `to_text()` | $O(n)$ | $O(n)$ | Duyệt toàn bộ $n$ nút để tạo chuỗi kết quả dài tỉ lệ với $n$ |

**So sánh với giải pháp cũ (`list` Python + `pop(0)`):**
- Trong thực tế vận hành bưu cục, hai thao tác xảy ra thường xuyên nhất là **lấy số** (`take_number`) và **gọi khách** (`remove_first`).
- Với `list`, `pop(0)` phải dời toàn bộ $n - 1$ phần tử còn lại sang trái mỗi lần gọi khách ($O(n)$).
- Với danh sách liên kết đơn có `head` và `tail`, cả hai thao tác lõi đều đạt **$O(1)$**, đồng thời vẫn hỗ trợ khách bỏ về ở bất kỳ vị trí nào an toàn không làm mất khách khi cập nhật đúng `tail`.
