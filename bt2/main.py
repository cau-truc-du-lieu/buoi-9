"""Chương trình menu dòng lệnh danh sách Xem tiếp FPT Play. Chạy: python main.py"""
from xem_tiep import make_list, watch, finish, next_show


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== FPT PLAY - XEM TIẾP =====")
    print("1. Xem danh sách")
    print("2. Mở một chương trình")
    print("3. Xem tiếp")
    print("4. Đánh dấu đã xem xong")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shows = make_list()

    while True:
        show_menu()

        choice = input("Chọn chức năng (1-5): ").strip()

        match choice:
            case "1":
                print(shows.to_text())
                print(f"Có {shows.count()} chương trình")

            case "2":
                print("Thực hiện chức năng 2...")
            case "3":
                print("Thực hiện chức năng 3...")
            case "4":
                print("Thực hiện chức năng 4...")
            case "5":
                print("Thực hiện chức năng 5...")
            case _:  # Wildcard acts as the default 'else' case
                print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
