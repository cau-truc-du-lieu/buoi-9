"""Chương trình CLI quản lý hàng chờ nhận hàng Viettel Post."""

import sys

from hang_cho import WaitingLine, make_line, normalize_ticket

MENU_TEXT = """===== VIETTEL POST - HÀNG CHỜ NHẬN HÀNG =====
1. Xem hàng chờ
2. Lấy số
3. Gọi khách tiếp theo
4. Tra vị trí
5. Khách bỏ về
6. Thoát"""


def configure_utf8_io() -> None:
    """Đảm bảo luồng nhập xuất hỗ trợ UTF-8 (tiếng Việt có dấu) trên Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")


def handle_view_line(waiting_line: WaitingLine) -> None:
    """Chức năng 1: Hiển thị danh sách hàng chờ và tổng số khách."""
    print(waiting_line.to_text())
    print(f"Đang chờ: {len(waiting_line)} khách")


def handle_take_number(waiting_line: WaitingLine) -> None:
    """Chức năng 2: Cấp số mới cho khách đến sau cùng."""
    new_ticket = waiting_line.take_number()
    ahead_count = len(waiting_line) - 1
    print(f"Đã cấp số {new_ticket}. Phía trước có {ahead_count} khách.")


def handle_call_next(waiting_line: WaitingLine) -> None:
    """Chức năng 3: Gọi khách đứng đầu hàng đến quầy."""
    try:
        called_ticket = waiting_line.remove_first()
        print(f"Mời khách số {called_ticket} đến quầy.")
    except IndexError:
        print("Không còn khách trong hàng chờ.")


def handle_find_position(waiting_line: WaitingLine) -> None:
    """Chức năng 4: Tra cứu vị trí (đếm từ 1) của khách theo số thứ tự."""
    raw_ticket = input("Số thứ tự: ")
    ticket = normalize_ticket(raw_ticket)
    if ticket is None:
        print("Số thứ tự không hợp lệ. Vui lòng nhập theo dạng VP001.")
        return

    position = waiting_line.find_position(ticket)
    if position == -1:
        print(f"Không tìm thấy khách số {ticket} trong hàng chờ.")
    else:
        print(f"{ticket} đang ở vị trí {position}, còn {position - 1} khách phía trước.")


def handle_customer_leave(waiting_line: WaitingLine) -> None:
    """Chức năng 5: Xóa khách bỏ về khỏi hàng chờ ở bất kỳ vị trí nào."""
    raw_ticket = input("Số thứ tự: ")
    ticket = normalize_ticket(raw_ticket)
    if ticket is None:
        print("Số thứ tự không hợp lệ. Vui lòng nhập theo dạng VP001.")
        return

    removed = waiting_line.remove(ticket)
    if removed:
        print(f"Khách số {ticket} đã rời khỏi hàng chờ.")
    else:
        print(f"Không tìm thấy khách số {ticket} trong hàng chờ.")


def main() -> None:
    """Vòng lặp menu chính của chương trình Viettel Post Waiting Line CLI."""
    configure_utf8_io()
    waiting_line = make_line()

    while True:
        print(MENU_TEXT)
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nCảm ơn bạn đã sử dụng hệ thống. Tạm biệt!")
            break

        if choice == "1":
            handle_view_line(waiting_line)
        elif choice == "2":
            handle_take_number(waiting_line)
        elif choice == "3":
            handle_call_next(waiting_line)
        elif choice == "4":
            try:
                handle_find_position(waiting_line)
            except (EOFError, KeyboardInterrupt):
                print("\nCảm ơn bạn đã sử dụng hệ thống. Tạm biệt!")
                break
        elif choice == "5":
            try:
                handle_customer_leave(waiting_line)
            except (EOFError, KeyboardInterrupt):
                print("\nCảm ơn bạn đã sử dụng hệ thống. Tạm biệt!")
                break
        elif choice == "6":
            print("Cảm ơn bạn đã sử dụng hệ thống. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6.")

        print()


if __name__ == "__main__":
    main()
