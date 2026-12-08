"""Chương trình CLI quản lý đặt cọc trước CellphoneS (CellphoneS Pre-order CLI)."""

from __future__ import annotations

import sys
from typing import Optional

from dat_coc import (
    PreorderList,
    is_valid_code,
    make_list,
    normalize_code,
    to_text,
)

PAGE_SIZE = 3


def _configure_utf8_io() -> None:
    """Đảm bảo stdin/stdout dùng UTF-8 để hiển thị tiếng Việt ổn định trên Windows."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


def _parse_int(raw_text: str) -> Optional[int]:
    """Chuyển chuỗi người dùng nhập thành số nguyên, trả về None nếu không hợp lệ."""
    try:
        return int(raw_text.strip())
    except ValueError:
        return None


def _in_menu_chinh() -> None:
    """Hiển thị menu chính của chương trình."""
    print("===== CELLPHONES - ĐẶT CỌC TRƯỚC =====")
    print("1. Xem danh sách")
    print("2. Khách đặt cọc")
    print("3. Chèn khách ưu tiên")
    print("4. Hủy suất theo vị trí")
    print("5. Thoát")


def _xu_ly_xem_danh_sach(danh_sach: PreorderList) -> None:
    """Chức năng 1: Xem toàn bộ hoặc xem một trang 3 khách."""
    print("1. Toàn bộ  2. Một trang 3 khách")
    cach_xem = input("Chọn cách xem: ").strip()

    if cach_xem == "1":
        print(to_text(danh_sach.head))
        print(f"Tổng: {len(danh_sach)} khách")
        return

    if cach_xem == "2":
        if danh_sach.is_empty():
            print("Danh sách đang trống.")
            return

        raw_pos = input("Từ vị trí: ")
        vi_tri = _parse_int(raw_pos)
        gioi_han = len(danh_sach)
        if vi_tri is None or vi_tri < 1 or vi_tri > gioi_han:
            print(
                f"Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến {gioi_han}."
            )
            return

        for so_thu_tu, ma_khach in danh_sach.page(vi_tri, PAGE_SIZE):
            print(f"{so_thu_tu}. {ma_khach}")
        return

    print("Lựa chọn không hợp lệ.")


def _xu_ly_dat_coc(danh_sach: PreorderList) -> None:
    """Chức năng 2: Nhận khách đặt cọc mới (thêm vào cuối danh sách)."""
    raw_code = input("Mã khách: ")
    ma_khach = normalize_code(raw_code)
    try:
        vi_tri_moi = danh_sach.append(ma_khach)
    except ValueError as loi:
        print(loi)
        return

    print(f"Đã nhận cọc của {ma_khach}, vị trí {vi_tri_moi}.")


def _xu_ly_chen_uu_tien(danh_sach: PreorderList) -> None:
    """Chức năng 3: Chèn khách ưu tiên vào vị trí từ 1 đến n + 1.

    Kiểm tra định dạng và trùng mã khách trước khi yêu cầu nhập vị trí (Bẫy 5).
    """
    raw_code = input("Mã khách: ")
    ma_khach = normalize_code(raw_code)

    if not is_valid_code(ma_khach):
        print(
            "Mã khách không hợp lệ (đúng dạng: KH theo sau là ít nhất 3 chữ số, ví dụ KH106)."
        )
        return

    if danh_sach.contains(ma_khach):
        print(f"Mã khách {ma_khach} đã tồn tại trong danh sách.")
        return

    gioi_han = len(danh_sach) + 1
    raw_pos = input(f"Vị trí chèn (1-{gioi_han}): ")
    vi_tri = _parse_int(raw_pos)
    if vi_tri is None or vi_tri < 1 or vi_tri > gioi_han:
        print(
            f"Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến {gioi_han}."
        )
        return

    try:
        danh_sach.insert_at(vi_tri, ma_khach)
    except ValueError as loi:
        print(loi)
        return

    print(f"Đã chèn khách ưu tiên {ma_khach} vào vị trí {vi_tri}.")


def _xu_ly_huy_suat(danh_sach: PreorderList) -> None:
    """Chức năng 4: Hủy suất đặt cọc theo vị trí từ 1 đến n."""
    if danh_sach.is_empty():
        print("Danh sách đang trống, không có suất để hủy.")
        return

    gioi_han = len(danh_sach)
    raw_pos = input(f"Vị trí cần hủy (1-{gioi_han}): ")
    vi_tri = _parse_int(raw_pos)
    if vi_tri is None or vi_tri < 1 or vi_tri > gioi_han:
        print(
            f"Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến {gioi_han}."
        )
        return

    try:
        ma_da_huy = danh_sach.remove_at(vi_tri)
    except ValueError as loi:
        print(loi)
        return

    print(f"Đã hủy suất của {ma_da_huy} tại vị trí {vi_tri}.")


def main() -> None:
    """Vòng lặp chính điều phối menu CLI."""
    _configure_utf8_io()
    danh_sach = make_list()
    luot_dau = True

    while True:
        if not luot_dau:
            print()
        luot_dau = False

        _in_menu_chinh()
        try:
            lua_chon = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nĐã thoát chương trình.")
            break

        try:
            if lua_chon == "1":
                _xu_ly_xem_danh_sach(danh_sach)
            elif lua_chon == "2":
                _xu_ly_dat_coc(danh_sach)
            elif lua_chon == "3":
                _xu_ly_chen_uu_tien(danh_sach)
            elif lua_chon == "4":
                _xu_ly_huy_suat(danh_sach)
            elif lua_chon == "5":
                print("Đã thoát chương trình.")
                break
            else:
                print("Lựa chọn không hợp lệ.")
        except (EOFError, KeyboardInterrupt):
            print("\nĐã thoát chương trình.")
            break
        except Exception as loi:
            # Đảm bảo chương trình không bao giờ dừng đột ngột ở bất kỳ thao tác nào.
            print(f"Đã xảy ra lỗi: {loi}")


if __name__ == "__main__":
    main()
