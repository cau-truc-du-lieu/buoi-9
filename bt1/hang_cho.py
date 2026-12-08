"""Module nghiệp vụ hàng chờ nhận hàng Viettel Post bằng danh sách liên kết đơn."""

import re


# --- Có sẵn ---
class Node:
    """Nút trong danh sách liên kết đơn lưu số thứ tự khách hàng."""

    def __init__(self, value: str, next_node: "Node | None" = None) -> None:
        self.value = value
        self.next = next_node


def to_text(head: Node | None) -> str:
    """Chuyển danh sách liên kết từ head thành chuỗi dạng 'VP001 -> ... -> None'."""
    result = ""
    current = head
    while current is not None:
        result += f"{current.value} -> "
        current = current.next
    return result + "None"


# --- Kết thúc phần có sẵn ---

_TICKET_PATTERN = re.compile(r"^VP\d{3,}$")


def normalize_ticket(raw_ticket: str) -> str | None:
    """Chuẩn hóa và kiểm tra định dạng số thứ tự (ví dụ 'vp003' -> 'VP003').

    Trả về chuỗi đã chuẩn hóa nếu hợp lệ, ngược lại trả về None.
    """
    if not isinstance(raw_ticket, str):
        return None
    cleaned = raw_ticket.strip().upper()
    if _TICKET_PATTERN.match(cleaned) is None:
        return None
    return cleaned


class WaitingLine:
    """Hàng chờ Viettel Post cài đặt bằng danh sách liên kết đơn có head và tail."""

    def __init__(self) -> None:
        self.head: Node | None = None
        self.tail: Node | None = None
        self.count: int = 0
        self.issued_count: int = 0

    def __len__(self) -> int:
        """Trả về số khách đang chờ hiện tại — O(1)."""
        return self.count

    def is_empty(self) -> bool:
        """Kiểm tra hàng chờ có đang rỗng hay không — O(1)."""
        return self.head is None

    def add_last(self, ticket: str) -> None:
        """Thêm một khách mới vào cuối hàng (tail) — O(1)."""
        new_node = Node(ticket)
        if self.head is None:
            # Hàng rỗng: cả head và tail cùng trỏ tới nút mới
            self.head = new_node
            self.tail = new_node
        else:
            # Hàng có phần tử: nối sau tail hiện tại rồi cập nhật tail
            assert self.tail is not None
            self.tail.next = new_node
            self.tail = new_node
        self.count += 1

    def take_number(self) -> str:
        """Cấp số thứ tự mới tăng dần (không dùng lại số cũ) và thêm vào cuối hàng — O(1)."""
        self.issued_count += 1
        ticket = f"VP{self.issued_count:03d}"
        self.add_last(ticket)
        return ticket

    def remove_first(self) -> str:
        """Gọi và lấy khách ở đầu hàng (head) ra khỏi danh sách — O(1).

        Ném IndexError nếu hàng chờ đang rỗng.
        """
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")

        removed_ticket = self.head.value
        self.head = self.head.next
        if self.head is None:
            # Bẫy 2: vừa lấy phần tử cuối cùng, phải đưa tail về None
            self.tail = None
        self.count -= 1
        return removed_ticket

    def find_position(self, ticket: str) -> int:
        """Tìm vị trí (đếm từ 1) của khách theo số thứ tự; không thấy trả về -1 — O(n)."""
        target = normalize_ticket(ticket)
        if target is None:
            return -1

        position = 1
        current = self.head
        while current is not None:
            if current.value == target:
                return position
            current = current.next
            position += 1
        return -1

    def remove(self, ticket: str) -> bool:
        """Xóa khách bỏ về tại bất kỳ vị trí nào (head, giữa hoặc tail) — O(n).

        Trả về True nếu xóa thành công, False nếu không tìm thấy.
        """
        target = normalize_ticket(ticket)
        if target is None or self.head is None:
            return False

        # Trường hợp 1: khách bỏ về đang ở đầu hàng (head)
        if self.head.value == target:
            self.head = self.head.next
            if self.head is None:
                # Hàng chỉ có đúng 1 khách: đưa cả tail về None
                self.tail = None
            self.count -= 1
            return True

        # Trường hợp 2: duyệt tìm ở phần thân hoặc cuối hàng (tail)
        prev_node = self.head
        current = self.head.next
        while current is not None:
            if current.value == target:
                prev_node.next = current.next
                if current is self.tail:
                    # Bẫy 1: xóa nút tail phải lùi tail về nút liền trước
                    self.tail = prev_node
                self.count -= 1
                return True
            prev_node = current
            current = current.next

        return False

    def to_text(self) -> str:
        """Biểu diễn hàng chờ hiện tại dưới dạng chuỗi liên kết — O(n)."""
        return to_text(self.head)


def make_line() -> WaitingLine:
    """Tạo hàng chờ mẫu đã cấp sẵn 4 số từ VP001 đến VP004."""
    waiting_line = WaitingLine()
    for _ in range(4):
        waiting_line.take_number()
    return waiting_line
