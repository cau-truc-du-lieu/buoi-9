# Phân Tích & Thiết Kế — CellphoneS Pre-order CLI

## 1. Tổng quan cấu trúc dữ liệu

Danh sách đặt cọc (`PreorderList`) được cài đặt bằng **danh sách liên kết đơn có hai con trỏ `head`, `tail`** và biến đếm `size`:

- `Node(data, next)`: mỗi nút lưu mã khách đã chuẩn hóa (dạng `KH` + ít nhất 3 chữ số, viết hoa, ví dụ `KH101`) và con trỏ `next` trỏ tới nút tiếp theo (`None` ở nút cuối).
- `head`: trỏ tới khách đầu tiên (vị trí `1`), bằng `None` khi danh sách trống.
- `tail`: trỏ tới khách cuối cùng (vị trí `n`), bằng `None` khi danh sách trống.
- `size`: số lượng khách hiện tại `n` (`0` khi trống).
- **Không dùng `list` Python** để lưu trữ danh sách khách trong `PreorderList`.
- Vị trí giao tiếp với người dùng đếm từ **1** (`1 .. n`, riêng chèn là `1 .. n + 1`).

---

## 2. Phân tích Input / Output theo từng chức năng và từng bẫy dữ liệu

### Chức năng 1 — Xem danh sách (`1`)
- **Input**:
  - Lựa chọn menu phụ (`1`: Toàn bộ, `2`: Một trang 3 khách).
  - Nếu chọn `2` và danh sách không trống: nhập vị trí bắt đầu `start_pos`.
- **Output trường hợp thường**:
  - Cách `1`: in chuỗi `to_text(head)` (VD: `KH101 -> KH102 -> KH103 -> KH104 -> KH105 -> None`) và dòng `Tổng: <n> khách`.
  - Cách `2`: in tối đa 3 dòng theo dạng `<vị_trí>. <mã_khách>` từ `start_pos`.
- **Xử lý các bẫy**:
  - **Bẫy 3 (Trang cuối)**: khi `start_pos = n - 1` (VD `4` trong 5 khách), vòng lặp dừng ngay khi gặp `None`, chỉ in 2 dòng (`4. KH104`, `5. KH105`); khi `start_pos = n`, chỉ in 1 dòng.
  - **Bẫy 4 (Vị trí sai)**: `start_pos` là `0`, số âm, `> n`, hoặc không phải số nguyên (VD `abc`) → in `Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến <n>.` (giới hạn `<n>` cập nhật theo số khách hiện tại).
  - **Bẫy 5 (Menu phụ sai / danh sách trống)**:
    - Menu phụ khác `1`, `2` (VD `x`) → in `Lựa chọn không hợp lệ.`
    - Chọn cách `2` khi `n = 0` → in `Danh sách đang trống.` và không hỏi vị trí.
    - Chọn cách `1` khi `n = 0` → in `None` và `Tổng: 0 khách`.

### Chức năng 2 — Khách đặt cọc (`2`, thêm cuối)
- **Input**: chuỗi mã khách (VD `kh106`, `KH106`).
- **Output trường hợp thường**:
  - Chuẩn hóa mã (`strip().upper()`), nối vào sau `tail` trong $O(1)$, cập nhật `tail` và `size`.
  - In: `Đã nhận cọc của <MA>, vị trí <n_mới>.`
- **Xử lý các bẫy**:
  - **Bẫy 1 (Thêm vào cuối sau các thao tác trước)**: nhờ luôn duy trì đúng `tail` khi chèn/hủy ở cuối, khách đặt cọc mới luôn nối chính xác sau khách cuối cùng.
  - **Bẫy 2 (Danh sách đang rỗng)**: khi `head is None`, nút mới trở thành **cả `head` lẫn `tail`**, vị trí trả về là `1`.
  - **Bẫy 5 (Mã sai dạng / mã trùng)**:
    - Mã không khớp `^KH\d{3,}$` (VD `""`, `KH12`, `abc`, `123`) → in `Mã khách không hợp lệ (đúng dạng: KH theo sau là ít nhất 3 chữ số, ví dụ KH106).`
    - Mã đã có trong danh sách (so sánh sau chuẩn hóa) → in `Mã khách <MA> đã tồn tại trong danh sách.`

### Chức năng 3 — Chèn khách ưu tiên (`3`, vị trí `1` đến `n + 1`)
- **Input**:
  1. Mã khách (nhập và kiểm tra **trước**).
  2. Vị trí chèn `pos` trong khoảng `1 .. n + 1`.
- **Output trường hợp thường**:
  - Chèn nút mới đúng vị trí `pos`, cập nhật con trỏ liên quan và `size += 1`.
  - In: `Đã chèn khách ưu tiên <MA> vào vị trí <pos>.`
- **Xử lý các bẫy**:
  - **Bẫy 1 (Chèn ở cuối `pos = n + 1`)**: nối `tail.next = new_node` và **cập nhật `tail = new_node`** để các lượt đặt cọc sau không bị chèn sai chỗ.
  - **Bẫy 2 (Chèn ở đầu `pos = 1` / danh sách rỗng)**:
    - Nếu rỗng: `head = tail = new_node`.
    - Nếu không rỗng: `new_node.next = head`, `head = new_node` (`tail` giữ nguyên).
  - **Bẫy 4 (Vị trí sai)**: `pos` là `0`, `< 1`, `> n + 1`, hoặc không phải số nguyên → in `Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến <n+1>.`
  - **Bẫy 5 (Kiểm tra mã trước vị trí)**: nếu mã sai dạng hoặc trùng mã, báo lỗi và quay lại menu chính **ngay lập tức**, không hỏi vị trí. Trong hàm `insert_at(pos, raw_code)` cũng kiểm tra mã trước khi kiểm tra `pos`.

### Chức năng 4 — Hủy suất theo vị trí (`4`, vị trí `1` đến `n`)
- **Input**: vị trí cần hủy `pos` (`1 .. n`).
- **Output trường hợp thường**:
  - Gỡ nút tại vị trí `pos`, cập nhật con trỏ liên quan, `size -= 1`.
  - In: `Đã hủy suất của <MA_DA_HUY> tại vị trí <pos>.`
- **Xử lý các bẫy**:
  - **Bẫy 1 (Hủy ở cuối `pos = n`, với `n > 1`)**: đi tới `prev` (vị trí `n - 1`), gán `prev.next = None` và **cập nhật `tail = prev`** để tránh `tail` trỏ vào nút đã bị hủy (nút treo làm hỏng danh sách ở lần `append` kế tiếp).
  - **Bẫy 2 (Hủy ở đầu `pos = 1` / xóa phần tử duy nhất)**:
    - Gán `head = head.next`.
    - Nếu sau khi hủy `head is None` (vừa xóa khách cuối cùng còn lại) → **cập nhật `tail = None`**.
  - **Bẫy 4 (Vị trí sai)**: `pos` là `0`, `< 1`, `> n`, hoặc không phải số nguyên → in `Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến <n>.`
  - **Bẫy 5 (Danh sách trống)**: nếu `n = 0` → in `Danh sách đang trống, không có suất để hủy.` ngay lập tức, không hỏi vị trí.

### Chức năng 5 — Thoát (`5`) & Lựa chọn menu chính sai
- **Chọn `5`**: in `Đã thoát chương trình.` và kết thúc vòng lặp sạch sẽ.
- **Bẫy 5 (Menu chính sai)**: nhập ngoài `1..5` (VD `9`, `abc`, rỗng) → in `Lựa chọn không hợp lệ.` và lặp lại menu chính, không dừng chương trình.

---

## 3. Luồng chương trình (Mã giả)

### 3.1. Luồng điều phối CLI (`main.py`)

```text
KHỞI_TẠO danh_sach = make_list()   # KH101 -> KH102 -> KH103 -> KH104 -> KH105 -> None
LẶP VÔ HẠN:
    IN menu chính (1..5)
    ĐỌC lua_chon (nếu EOF/Ctrl+C -> in "Đã thoát chương trình." và THOÁT)

    NẾU lua_chon == "1":
        IN menu phụ: "1. Toàn bộ  2. Một trang 3 khách"
        ĐỌC cach_xem
        NẾU cach_xem == "1":
            IN to_text(danh_sach.head)
            IN "Tổng: {len(danh_sach)} khách"
        NGƯỢC LẠI NẾU cach_xem == "2":
            NẾU danh_sach.is_empty(): IN "Danh sách đang trống."
            NGƯỢC LẠI:
                ĐỌC raw_pos -> kiểm tra số nguyên trong [1, n]
                NẾU hợp lệ: duyệt danh_sach.page(pos, 3) và in "{i}. {ma}"
                NGƯỢC LẠI: in thông báo sai vị trí kèm giới hạn 1..n
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU lua_chon == "2":
        ĐỌC raw_code -> gọi danh_sach.append(raw_code)
        NẾU ValueError: IN thông báo lỗi
        NGƯỢC LẠI: IN "Đã nhận cọc của {ma}, vị trí {pos}."

    NGƯỢC LẠI NẾU lua_chon == "3":
        ĐỌC raw_code -> chuẩn hóa ma
        NẾU ma sai định dạng HOẶC danh_sach.contains(ma):
            IN thông báo lỗi và TIẾP TỤC vòng lặp (không hỏi vị trí)
        ĐỌC raw_pos (giới hạn 1..n+1) -> kiểm tra số nguyên trong [1, n+1]
        NẾU hợp lệ: gọi danh_sach.insert_at(pos, ma), IN xác nhận
        NGƯỢC LẠI: IN thông báo sai vị trí kèm giới hạn 1..n+1

    NGƯỢC LẠI NẾU lua_chon == "4":
        NẾU danh_sach.is_empty():
            IN "Danh sách đang trống, không có suất để hủy."
            TIẾP TỤC vòng lặp
        ĐỌC raw_pos (giới hạn 1..n) -> kiểm tra số nguyên trong [1, n]
        NẾU hợp lệ: ma = danh_sach.remove_at(pos), IN xác nhận
        NGƯỢC LẠI: IN thông báo sai vị trí kèm giới hạn 1..n

    NGƯỢC LẠI NẾU lua_chon == "5":
        IN "Đã thoát chương trình."
        THOÁT vòng lặp

    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ."
```

### 3.2. Mã giả thao tác cốt lõi (`PreorderList`)

- **`insert_at(pos, raw_code)`**:
  1. Chuẩn hóa và kiểm tra `raw_code` (định dạng + chưa tồn tại).
  2. Kiểm tra `pos` là số nguyên và `1 <= pos <= size + 1`.
  3. Tạo `new_node = Node(code)`.
  4. Nếu `head is None`: `head = tail = new_node`.
  5. Ngược lại nếu `pos == 1`: `new_node.next = head`; `head = new_node`.
  6. Ngược lại nếu `pos == size + 1`: `tail.next = new_node`; `tail = new_node`.
  7. Ngược lại (`2 <= pos <= size`): đi `pos - 2` bước từ `head` để lấy `prev`; `new_node.next = prev.next`; `prev.next = new_node`.
  8. `size += 1`.

- **`remove_at(pos)`**:
  1. Nếu `size == 0`: báo lỗi danh sách trống.
  2. Kiểm tra `pos` là số nguyên và `1 <= pos <= size`.
  3. Nếu `pos == 1`: lấy `head.data`, `head = head.next`; nếu `head is None` thì `tail = None`.
  4. Ngược lại: đi `pos - 2` bước từ `head` để lấy `prev`; `target = prev.next`; `prev.next = target.next`; nếu `target is tail` thì `tail = prev`.
  5. `size -= 1`, trả về mã đã xóa.

---

## 4. Sơ đồ con trỏ (Pointer Diagrams)

### 4.1. Chèn vào vị trí `1` (đầu danh sách)

**Trường hợp A — Danh sách đang rỗng (`n = 0`)**:
```text
Trước:  head = None,  tail = None

Sau:    head ──► [ KH200 | None ] ◄── tail
```
- **Node đổi `next`**: không có (`new_node.next = None`).
- **Đổi `head`?**: **Có** (`head = new_node`).
- **Đổi `tail`?**: **Có** (`tail = new_node`).

**Trường hợp B — Danh sách không rỗng (`n >= 1`)**:
```text
Trước:  head ──► [ KH101 ] ──► [ KH102 ] ──► ... ──► [ KH105 | None ] ◄── tail

Bước 1: new_node.next = head
        [ KH200 ] ──► [ KH101 ] ──► [ KH102 ] ──► ... ──► [ KH105 | None ] ◄── tail
                         ▲
                        head

Bước 2: head = new_node
        head ──► [ KH200 ] ──► [ KH101 ] ──► [ KH102 ] ──► ... ──► [ KH105 | None ] ◄── tail
```
- **Node đổi `next`**: chỉ `new_node.next = head` (nút cũ không cần đổi `next`).
- **Đổi `head`?**: **Có** (`head = new_node`).
- **Đổi `tail`?**: **Không**.

---

### 4.2. Chèn vào giữa (vị trí `k`, với `2 <= k <= n`, ví dụ `k = 3`)

```text
Trước:  head ──► [ KH101 ] ──► [ KH102 ] ──────────────► [ KH103 ] ──► ... ──► [ KH105 | None ] ◄── tail
                                  ▲
                                 prev (vị trí k - 1 = 2)

Bước 1: new_node.next = prev.next  (trỏ tới KH103)
Bước 2: prev.next = new_node       (KH102 trỏ tới KH201)

Sau:    head ──► [ KH101 ] ──► [ KH102 ] ──► [ KH201 ] ──► [ KH103 ] ──► ... ──► [ KH105 | None ] ◄── tail
```
- **Node đổi `next`**: `new_node.next` (trỏ tới `prev.next` cũ) và **`prev.next`** (trỏ tới `new_node`).
  *(Lưu ý thứ tự: phải gán `new_node.next = prev.next` trước khi gán `prev.next = new_node` để không làm mất phần đuôi danh sách.)*
- **Đổi `head`?**: **Không**.
- **Đổi `tail`?**: **Không**.

---

### 4.3. Chèn vào vị trí `n + 1` (cuối danh sách — Bẫy 1)

```text
Trước:  head ──► [ KH101 ] ──► ... ──► [ KH105 | None ] ◄── tail

Bước 1: tail.next = new_node
        head ──► [ KH101 ] ──► ... ──► [ KH105 ] ──► [ KH202 | None ]
                                          ▲
                                         tail (cũ)

Bước 2: tail = new_node
        head ──► [ KH101 ] ──► ... ──► [ KH105 ] ──► [ KH202 | None ] ◄── tail (mới)
```
- **Node đổi `next`**: **`tail` cũ** (`old_tail.next = new_node`), và `new_node.next = None`.
- **Đổi `head`?**: **Không** (khi `n >= 1`; chỉ đổi khi danh sách rỗng).
- **Đổi `tail`?**: **Có** (`tail = new_node`).
- **Giải thích lỗi bản cũ**: Bản cũ quên bước 2 (`tail = new_node`), nên `tail` vẫn trỏ ở `KH105`. Khi khách tiếp theo `KH203` đặt cọc (`append`), lệnh `tail.next = KH203` ghi đè liên kết của `KH105`, làm **mất hẳn `KH202`** (hoặc chèn sai vị trí trước phần đuôi).

---

### 4.4. Hủy ở vị trí `n` (cuối danh sách — Bẫy 1 & Bẫy 2)

**Trường hợp A — Danh sách có nhiều hơn 1 khách (`n > 1`)**:
```text
Trước:  head ──► [ KH101 ] ──► ... ──► [ KH104 ] ──► [ KH105 | None ] ◄── tail
                                          ▲               ▲
                                         prev          target (vị trí n)

Bước 1: prev.next = target.next  (= None)
        head ──► [ KH101 ] ──► ... ──► [ KH104 | None ]    [ KH105 | None ] ◄── tail (cũ - LỖI nếu không cập nhật!)

Bước 2: tail = prev
        head ──► [ KH101 ] ──► ... ──► [ KH104 | None ] ◄── tail (mới)
```
- **Node đổi `next`**: **`prev` (vị trí `n - 1`)** đổi `prev.next = None`.
- **Đổi `head`?**: **Không**.
- **Đổi `tail`?**: **Có** (`tail = prev`).
- **Giải thích lỗi bản cũ**: Nếu quên cập nhật `tail = prev`, con trỏ `tail` vẫn trỏ vào nút `KH105` đã bị tách khỏi chuỗi từ `head`. Lần `append` sau sẽ nối khách mới vào sau `KH105` (nút mồ côi), không bao giờ xuất hiện khi duyệt từ `head` → danh sách hỏng.

**Trường hợp B — Danh sách chỉ có đúng 1 khách (`n = 1`, hủy vị trí `1 = n`)**:
```text
Trước:  head ──► [ KH101 | None ] ◄── tail

Bước 1: head = head.next  (= None)
Bước 2: Vì head is None -> tail = None

Sau:    head = None,  tail = None
```
- **Node đổi `next`**: không có.
- **Đổi `head`?**: **Có** (`head = None`).
- **Đổi `tail`?**: **Có** (`tail = None`).

### 4.5. Bảng tóm tắt thay đổi con trỏ

| Thao tác | Node đổi `.next` | Đổi `head`? | Đổi `tail`? |
| :--- | :--- | :---: | :---: |
| Chèn vị trí `1` (rỗng) | Không | **Có** (`= new_node`) | **Có** (`= new_node`) |
| Chèn vị trí `1` (`n >= 1`) | `new_node.next = head` | **Có** (`= new_node`) | Không |
| Chèn vị trí giữa `k` (`2..n`) | `new_node.next`, `prev.next` | Không | Không |
| Chèn vị trí `n + 1` (`n >= 1`) | `old_tail.next = new_node` | Không | **Có** (`= new_node`) |
| Hủy vị trí `1` (`n = 1`) | Không | **Có** (`= None`) | **Có** (`= None`) |
| Hủy vị trí `1` (`n > 1`) | Không | **Có** (`= head.next`) | Không |
| Hủy vị trí giữa `k` (`2..n-1`) | `prev.next = target.next` | Không | Không |
| Hủy vị trí `n` (`n > 1`) | `prev.next = None` | Không | **Có** (`= prev`) |

---

## 5. Phân tích số node đi qua, độ phức tạp Big-O & So sánh với `list` Python

### 5.1. Số node phải đi qua khi chèn và hủy ở vị trí `k`

*(Tính số node cần chạm/duyệt để xác định điểm thao tác, chưa tính bước kiểm tra trùng mã `contains`.)*

- **Khi chèn ở vị trí `k` (`insert_at`)**:
  - `k = 1` (đầu danh sách): truy cập trực tiếp `head` → **0 bước duyệt** (chỉ thao tác hằng số, $O(1)$).
  - `k = n + 1` (cuối danh sách): truy cập trực tiếp `tail` → **1 node (`tail`)**, không phải duyệt từ đầu ($O(1)$).
  - `2 <= k <= n` (giữa danh sách): phải đi từ `head` (vị trí 1) qua `k - 2` liên kết để dừng tại `prev` (vị trí `k - 1`) → đi qua **`k - 1` node**.
  - *(Lưu ý thực tế trong nghiệp vụ CellphoneS: vì cần kiểm tra mã khách chưa trùng bằng `contains(code)` trước khi chèn, toàn bộ thao tác kiểm tra + chèn sẽ duyệt tối đa `n` node → $O(n)$ tổng thể; riêng thao tác nối con trỏ `insert_at` ở đầu/cuối là $O(1)$ và ở vị trí `k` là $O(k)$.)*

- **Khi hủy ở vị trí `k` (`remove_at`)**:
  - `k = 1` (đầu danh sách): truy cập trực tiếp `head` → **1 node (`head`)**, $O(1)$.
  - `2 <= k <= n` (giữa **và kể cả cuối `k = n`**): phải đi từ `head` qua `k - 2` liên kết để dừng tại `prev` (vị trí `k - 1`) và đọc `target = prev.next` → đi qua **`k - 1` node** để tới `prev` (tổng chạm `k` node tính cả `target`).
  - **Điểm quan trọng ở `k = n`**: dù có con trỏ `tail`, đây là **danh sách liên kết đơn** (không có con trỏ ngược `prev`), nên muốn cập nhật `tail` về node `n - 1` vẫn **bắt buộc phải duyệt từ `head` qua `n - 1` node** → $O(n)$.

### 5.2. Bảng độ phức tạp Big-O

Gọi $n$ là số khách hiện có trong danh sách, $k$ là vị trí thao tác ($1 \le k \le n$ hoặc $n + 1$), và $p$ là kích thước trang (ở đây $p = 3$ là hằng số).

| Phương thức | Thời gian (Tốt nhất) | Thời gian (Theo vị trí $k$) | Thời gian (Xấu nhất) | Bộ nhớ phụ | Ghi chú |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `get(k)` | $O(1)$ ($k = 1$) | $O(k)$ | $O(n)$ ($k = n$) | $O(1)$ | Phải duyệt tuần tự từ `head` |
| `insert_at(k, ma)` *(riêng thao tác chèn)* | $O(1)$ ($k = 1$ hoặc $k = n + 1$) | $O(k)$ (khi $2 \le k \le n$) | $O(n)$ ($k = n$) | $O(1)$ | Đầu/cuối là $O(1)$ nhờ `head`/`tail`; tính cả kiểm tra trùng `contains` thì là $O(n)$ |
| `remove_at(k)` | $O(1)$ ($k = 1$) | $O(k)$ | $O(n)$ ($k = n$) | $O(1)$ | Hủy cuối vẫn $O(n)$ vì danh sách liên kết đơn không có con trỏ ngược |
| `page(k, p=3)` | $O(1)$ ($k = 1, p = 3$) | $O(k + p) = O(k)$ | $O(n)$ ($k = n$) | $O(p) = O(1)$ | Duyệt $k - 1$ bước tới đầu trang rồi đọc tối đa $3$ node |
| `append(ma)` *(riêng thao tác nối)* | $O(1)$ | $O(1)$ | $O(1)$ | $O(1)$ | Nối trực tiếp sau `tail`; tính cả kiểm tra trùng thì $O(n)$ |

### 5.3. So sánh với `list` Python khi chèn ở vị trí `1`

| Tiêu chí | Danh sách liên kết đơn (`PreorderList.insert_at(1, ma)`) | `list` Python (`ds.insert(0, ma)`) |
| :--- | :--- | :--- |
| **Cơ chế bên dưới** | Các `Node` rời rạc nối bằng con trỏ `next`, giữ tham chiếu `head` | Mảng động liên tiếp trong bộ nhớ (contiguous array of pointers) |
| **Việc phải làm khi chèn ở vị trí 1** | Cấp phát 1 `Node`, gán `new_node.next = head`, cập nhật `head = new_node` (và `tail` nếu rỗng). **Không dời bất kỳ khách nào.** | Phải **dịch chuyển toàn bộ $n$ phần tử** từ chỉ số `0..n-1` sang `1..n` để nhường chỗ cho vị trí `0`; nếu mảng đã đầy dung lượng còn phải cấp phát vùng nhớ mới và chép lại toàn bộ $n$ phần tử. |
| **Độ phức tạp thời gian (riêng bước chèn)** | **$O(1)$** (hằng số, không phụ thuộc số lượng khách $n$) | **$O(n)$** (tỉ lệ thuận với số lượng khách hiện có $n$) |
| **Đổi lại (Trade-off)** | Truy cập theo chỉ số `get(k)` tốn $O(k)$ và mỗi node tốn thêm bộ nhớ cho con trỏ `next`. | Truy cập ngẫu nhiên `ds[k - 1]` chỉ tốn $O(1)$ và gọn bộ nhớ cache hơn. |
