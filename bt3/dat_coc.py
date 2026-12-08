"""Module nghiệp vụ quản lý danh sách đặt cọc trước CellphoneS.

Cài đặt bằng danh sách liên kết đơn có hai con trỏ `head` và `tail`.
Các phương thức của `PreorderList` không dùng list Python để lưu dữ liệu,
và không gọi `input()` hay `print()`.
"""

from __future__ import annotations

import re
from typing import List, Optional, Tuple

# Định dạng mã khách hợp lệ: bắt đầu bằng "KH" theo sau là ít nhất 3 chữ số (VD: KH101).
_CODE_PATTERN = re.compile(r"^KH\d{3,}$")


class Node:
    """Có sẵn: Một nút trong danh sách liên kết đơn."""

    def __init__(self, data: str, next_node: Optional["Node"] = None) -> None:
        self.data: str = data
        self.next: Optional["Node"] = next_node


def to_text(head: Optional[Node]) -> str:
    """Có sẵn: Biểu diễn danh sách liên kết từ `head` thành chuỗi `A -> B -> None`."""
    ket_qua = ""
    current = head
    while current is not None:
        ket_qua += f"{current.data} -> "
        current = current.next
    return ket_qua + "None"


def normalize_code(raw_code: str) -> str:
    """Chuẩn hóa mã khách: bỏ khoảng trắng hai đầu và viết hoa."""
    if not isinstance(raw_code, str):
        return ""
    return raw_code.strip().upper()


def is_valid_code(code: str) -> bool:
    """Kiểm tra mã khách đã chuẩn hóa có đúng định dạng `KH` + >= 3 chữ số không."""
    return bool(_CODE_PATTERN.fullmatch(code))


def _is_strict_int(value: object) -> bool:
    """Kiểm tra giá trị là số nguyên thực thụ (loại trừ `bool`)."""
    return isinstance(value, int) and not isinstance(value, bool)


class PreorderList:
    """Danh sách khách đặt cọc bằng danh sách liên kết đơn có `head` và `tail`."""

    def __init__(self) -> None:
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self.size: int = 0

    def __len__(self) -> int:
        return self.size

    def is_empty(self) -> bool:
        """Trả về True nếu danh sách hiện không có khách nào."""
        return self.size == 0

    def contains(self, raw_code: str) -> bool:
        """Kiểm tra mã khách đã có trong danh sách chưa (duyệt tuyến tính O(n))."""
        code = normalize_code(raw_code)
        current = self.head
        while current is not None:
            if current.data == code:
                return True
            current = current.next
        return False

    def _validate_new_code(self, raw_code: str) -> str:
        """Chuẩn hóa và kiểm tra hợp lệ + chưa trùng cho mã khách mới."""
        code = normalize_code(raw_code)
        if not is_valid_code(code):
            raise ValueError(
                "Mã khách không hợp lệ (đúng dạng: KH theo sau là ít nhất 3 chữ số, ví dụ KH106)."
            )
        if self.contains(code):
            raise ValueError(f"Mã khách {code} đã tồn tại trong danh sách.")
        return code

    def get(self, pos: int) -> str:
        """Lấy mã khách tại vị trí `pos` (đếm từ 1 đến `size`)."""
        if self.size == 0:
            raise ValueError("Danh sách đang trống.")
        if not _is_strict_int(pos) or pos < 1 or pos > self.size:
            raise ValueError(
                f"Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến {self.size}."
            )

        current = self.head
        # Đi qua (pos - 1) liên kết để tới đúng node ở vị trí pos.
        for _ in range(pos - 1):
            assert current is not None
            current = current.next
        assert current is not None
        return current.data

    def append(self, raw_code: str) -> int:
        """Thêm khách đặt cọc mới vào cuối danh sách trong O(1), trả về vị trí mới."""
        code = self._validate_new_code(raw_code)
        new_node = Node(code)

        if self.head is None:
            # Danh sách rỗng: node mới vừa là head vừa là tail.
            self.head = new_node
            self.tail = new_node
        else:
            # Danh sách có phần tử: nối sau tail và cập nhật tail.
            assert self.tail is not None
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1
        return self.size

    def insert_at(self, pos: int, raw_code: str) -> None:
        """Chèn khách ưu tiên vào vị trí `pos` (từ 1 đến `size + 1`).

        Kiểm tra mã khách (định dạng, trùng) trước khi kiểm tra vị trí.
        """
        # Bẫy 5: luôn kiểm tra mã khách trước khi kiểm tra vị trí.
        code = self._validate_new_code(raw_code)

        max_pos = self.size + 1
        if not _is_strict_int(pos) or pos < 1 or pos > max_pos:
            raise ValueError(
                f"Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến {max_pos}."
            )

        new_node = Node(code)

        if self.head is None:
            # Bẫy 2: danh sách rỗng -> node mới vừa là head vừa là tail.
            self.head = new_node
            self.tail = new_node
        elif pos == 1:
            # Bẫy 2: chèn ở đầu danh sách không rỗng -> đổi head, giữ nguyên tail.
            new_node.next = self.head
            self.head = new_node
        elif pos == self.size + 1:
            # Bẫy 1: chèn ở cuối (n + 1) -> nối sau tail và cập nhật tail trong O(1).
            assert self.tail is not None
            self.tail.next = new_node
            self.tail = new_node
        else:
            # Chèn ở giữa (2 <= pos <= n): đi tới node đứng ngay trước vị trí pos.
            prev_node = self.head
            for _ in range(pos - 2):
                assert prev_node is not None
                prev_node = prev_node.next
            assert prev_node is not None
            new_node.next = prev_node.next
            prev_node.next = new_node

        self.size += 1

    def remove_at(self, pos: int) -> str:
        """Hủy suất tại vị trí `pos` (1 đến `size`) và trả về mã khách đã hủy."""
        if self.size == 0 or self.head is None:
            raise ValueError("Danh sách đang trống, không có suất để hủy.")

        if not _is_strict_int(pos) or pos < 1 or pos > self.size:
            raise ValueError(
                f"Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến {self.size}."
            )

        if pos == 1:
            # Bẫy 2: hủy ở đầu -> dời head sang node kế tiếp.
            removed_code = self.head.data
            self.head = self.head.next
            if self.head is None:
                # Nếu danh sách chỉ có 1 phần tử và vừa bị xóa -> tail cũng thành None.
                self.tail = None
        else:
            # Hủy ở giữa hoặc cuối: đi tới node đứng ngay trước vị trí cần hủy.
            prev_node = self.head
            for _ in range(pos - 2):
                assert prev_node is not None
                prev_node = prev_node.next
            assert prev_node is not None and prev_node.next is not None

            target_node = prev_node.next
            removed_code = target_node.data
            prev_node.next = target_node.next

            if target_node is self.tail:
                # Bẫy 1: hủy khách cuối -> cập nhật tail về prev_node.
                self.tail = prev_node

        self.size -= 1
        return removed_code

    def page(self, start_pos: int, page_size: int = 3) -> List[Tuple[int, str]]:
        """Lấy tối đa `page_size` khách bắt đầu từ vị trí `start_pos` (đếm từ 1).

        Trả về danh sách các cặp `(vi_tri, ma_khach)` của riêng trang đó,
        không chuyển toàn bộ danh sách liên kết thành list Python.
        """
        if self.size == 0:
            raise ValueError("Danh sách đang trống.")

        if not _is_strict_int(start_pos) or start_pos < 1 or start_pos > self.size:
            raise ValueError(
                f"Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến {self.size}."
            )

        if not _is_strict_int(page_size) or page_size < 1:
            raise ValueError("Kích thước trang phải là số nguyên dương.")

        # Đi tới node đầu trang ở vị trí start_pos.
        current = self.head
        for _ in range(start_pos - 1):
            assert current is not None
            current = current.next

        # Đọc tối đa page_size khách (Bẫy 3: dừng sớm nếu chạm None ở cuối danh sách).
        trang: List[Tuple[int, str]] = []
        current_pos = start_pos
        while current is not None and len(trang) < page_size:
            trang.append((current_pos, current.data))
            current = current.next
            current_pos += 1

        return trang


def make_list() -> PreorderList:
    """Có sẵn: Tạo danh sách đặt cọc mẫu gồm KH101 đến KH105."""
    danh_sach = PreorderList()
    for so_thu_tu in range(101, 106):
        danh_sach.append(f"KH{so_thu_tu}")
    return danh_sach
