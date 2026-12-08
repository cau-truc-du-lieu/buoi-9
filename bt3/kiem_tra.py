"""Bộ kiểm thử tự động 6 mục cho module CellphoneS Pre-order CLI.

Chạy lệnh: python kiem_tra.py
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Callable, List, Tuple

from dat_coc import Node, PreorderList, make_list, to_text


def _configure_utf8_stdout() -> None:
    """Đảm bảo in tiếng Việt đúng mã hóa UTF-8 trên Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass


def _assert_raises_value_error(func: Callable[[], object], expected_substr: str = "") -> None:
    """Khẳng định hàm ném ValueError (và chứa chuỗi con mong đợi nếu có)."""
    try:
        func()
    except ValueError as err:
        if expected_substr and expected_substr not in str(err):
            raise AssertionError(
                f"Thông báo lỗi không chứa '{expected_substr}'. Thực tế: '{err}'"
            ) from err
        return
    raise AssertionError("Kỳ vọng ném ValueError nhưng hàm lại chạy thành công.")


def _kiem_tra_toan_ven_lien_ket(ds: PreorderList, ky_vong: List[str]) -> None:
    """Xác minh toàn vẹn head, tail, tail.next, size và thứ tự toàn bộ node."""
    assert len(ds) == len(ky_vong), f"Sai size: {len(ds)} != {len(ky_vong)}"
    if not ky_vong:
        assert ds.head is None and ds.tail is None, "Danh sách rỗng phải có head=None và tail=None"
        assert to_text(ds.head) == "None"
        return

    assert ds.head is not None and ds.tail is not None
    assert ds.head.data == ky_vong[0], f"head sai: {ds.head.data} != {ky_vong[0]}"
    assert ds.tail.data == ky_vong[-1], f"tail sai: {ds.tail.data} != {ky_vong[-1]}"
    assert ds.tail.next is None, "tail.next phải là None"

    # Duyệt trực tiếp qua các Node để xác minh liên kết liên tục tới đúng tail.
    current = ds.head
    last_node = None
    dem = 0
    while current is not None:
        assert isinstance(current, Node)
        assert current.data == ky_vong[dem], f"Node thứ {dem + 1} sai: {current.data} != {ky_vong[dem]}"
        last_node = current
        current = current.next
        dem += 1
    assert dem == len(ky_vong)
    assert last_node is ds.tail, "Con trỏ tail không trỏ tới node cuối cùng thực sự!"


def muc_1_khoi_tao_va_cau_truc() -> None:
    """Mục 1: make_list(), to_text(), get() và xác minh không dùng list Python để lưu."""
    ds = make_list()
    _kiem_tra_toan_ven_lien_ket(ds, ["KH101", "KH102", "KH103", "KH104", "KH105"])
    assert to_text(ds.head) == "KH101 -> KH102 -> KH103 -> KH104 -> KH105 -> None"

    # Kiểm tra get() cho từng vị trí từ 1 đến 5.
    for idx, code in enumerate(["KH101", "KH102", "KH103", "KH104", "KH105"], start=1):
        assert ds.get(idx) == code

    _assert_raises_value_error(lambda: ds.get(0), "1 đến 5")
    _assert_raises_value_error(lambda: ds.get(6), "1 đến 5")

    # Không thuộc tính nào của PreorderList được lưu bằng list Python.
    for attr_name, attr_val in ds.__dict__.items():
        assert not isinstance(attr_val, list), (
            f"Thuộc tính '{attr_name}' của PreorderList không được dùng list Python!"
        )


def muc_2_chen_va_dat_coc_bay_1_2() -> None:
    """Mục 2: append() và insert_at() ở đầu, giữa, cuối (n+1) và danh sách rỗng."""
    ds = make_list()

    # Đặt cọc thêm cuối (chuẩn hóa chữ thường -> hoa).
    pos = ds.append("kh106")
    assert pos == 6
    _kiem_tra_toan_ven_lien_ket(ds, ["KH101", "KH102", "KH103", "KH104", "KH105", "KH106"])

    # Bẫy 2: Chèn vào vị trí 1 (đổi head, giữ nguyên tail).
    ds.insert_at(1, "KH200")
    _kiem_tra_toan_ven_lien_ket(
        ds, ["KH200", "KH101", "KH102", "KH103", "KH104", "KH105", "KH106"]
    )

    # Chèn vào giữa (vị trí 4).
    ds.insert_at(4, "KH201")
    _kiem_tra_toan_ven_lien_ket(
        ds, ["KH200", "KH101", "KH102", "KH201", "KH103", "KH104", "KH105", "KH106"]
    )

    # Bẫy 1: Chèn vào cuối (n + 1 = 9) -> phải cập nhật tail!
    ds.insert_at(9, "KH202")
    _kiem_tra_toan_ven_lien_ket(
        ds, ["KH200", "KH101", "KH102", "KH201", "KH103", "KH104", "KH105", "KH106", "KH202"]
    )

    # Đặt cọc tiếp ngay sau khi chèn cuối: nếu tail sai thì khách mới sẽ chèn sai chỗ!
    pos_after = ds.append("KH203")
    assert pos_after == 10
    _kiem_tra_toan_ven_lien_ket(
        ds,
        ["KH200", "KH101", "KH102", "KH201", "KH103", "KH104", "KH105", "KH106", "KH202", "KH203"],
    )

    # Bẫy 2: Chèn vào danh sách rỗng -> node mới vừa là head vừa là tail.
    ds_rong = PreorderList()
    ds_rong.insert_at(1, "KH901")
    assert ds_rong.head is ds_rong.tail
    _kiem_tra_toan_ven_lien_ket(ds_rong, ["KH901"])
    ds_rong.append("KH902")
    _kiem_tra_toan_ven_lien_ket(ds_rong, ["KH901", "KH902"])


def muc_3_huy_suat_bay_1_2() -> None:
    """Mục 3: remove_at() ở đầu, giữa, cuối (n) và xóa cạn về danh sách rỗng."""
    ds = make_list()  # KH101..KH105

    # Bẫy 2: Hủy ở đầu (vị trí 1).
    assert ds.remove_at(1) == "KH101"
    _kiem_tra_toan_ven_lien_ket(ds, ["KH102", "KH103", "KH104", "KH105"])

    # Hủy ở giữa (vị trí 2 -> KH103).
    assert ds.remove_at(2) == "KH103"
    _kiem_tra_toan_ven_lien_ket(ds, ["KH102", "KH104", "KH105"])

    # Bẫy 1: Hủy khách cuối (vị trí 3 -> KH105) -> phải cập nhật tail về KH104.
    assert ds.remove_at(3) == "KH105"
    _kiem_tra_toan_ven_lien_ket(ds, ["KH102", "KH104"])

    # Sau khi hủy cuối, thêm khách mới phải nối đúng sau KH104 (không làm hỏng danh sách).
    assert ds.append("KH106") == 3
    _kiem_tra_toan_ven_lien_ket(ds, ["KH102", "KH104", "KH106"])

    # Xóa sạch tới khi rỗng (kiểm tra trạng thái còn 1 phần tử rồi xóa thành rỗng).
    assert ds.remove_at(3) == "KH106"
    assert ds.remove_at(1) == "KH102"
    assert ds.head is ds.tail and ds.head is not None and ds.head.data == "KH104"
    assert ds.remove_at(1) == "KH104"
    _kiem_tra_toan_ven_lien_ket(ds, [])

    # Danh sách rỗng sau khi xóa hết vẫn hoạt động bình thường khi thêm lại.
    assert ds.append("KH500") == 1
    _kiem_tra_toan_ven_lien_ket(ds, ["KH500"])


def muc_4_phan_trang_bay_3() -> None:
    """Mục 4: page() xem từng trang 3 khách và Bẫy 3 (trang cuối ít hơn 3 khách)."""
    ds = make_list()  # KH101..KH105

    assert ds.page(1, 3) == [(1, "KH101"), (2, "KH102"), (3, "KH103")]
    assert ds.page(2, 3) == [(2, "KH102"), (3, "KH103"), (4, "KH104")]
    assert ds.page(3, 3) == [(3, "KH103"), (4, "KH104"), (5, "KH105")]
    # Bẫy 3: Trang bắt đầu ở n - 1 (= 4) chỉ có 2 khách.
    assert ds.page(4, 3) == [(4, "KH104"), (5, "KH105")]
    # Trang bắt đầu ở n (= 5) chỉ có 1 khách.
    assert ds.page(5, 3) == [(5, "KH105")]

    _assert_raises_value_error(lambda: ds.page(0, 3), "1 đến 5")
    _assert_raises_value_error(lambda: ds.page(6, 3), "1 đến 5")

    ds_rong = PreorderList()
    _assert_raises_value_error(lambda: ds_rong.page(1, 3), "trống")


def muc_5_bay_du_lieu_dau_vao_bay_4_5() -> None:
    """Mục 5: Bẫy 4 (vị trí sai) & Bẫy 5 (mã sai dạng, trùng mã, kiểm tra mã trước vị trí, hủy rỗng)."""
    ds = make_list()

    # Mã sai dạng.
    for ma_sai in ["", "   ", "KH", "KH12", "AB101", "KH12A", "101"]:
        _assert_raises_value_error(lambda m=ma_sai: ds.append(m), "Mã khách không hợp lệ")

    # Trùng mã (không phân biệt hoa/thường và khoảng trắng).
    _assert_raises_value_error(lambda: ds.append("kh101"), "đã tồn tại")
    _assert_raises_value_error(lambda: ds.insert_at(1, " KH105 "), "đã tồn tại")

    # Bẫy 5: Kiểm tra mã TRƯỚC vị trí trong insert_at (dù vị trí cũng sai).
    _assert_raises_value_error(lambda: ds.insert_at(999, "SAI"), "Mã khách không hợp lệ")
    _assert_raises_value_error(lambda: ds.insert_at(0, "KH102"), "đã tồn tại")

    # Bẫy 4: Vị trí sai (0, âm, vượt giới hạn, không phải số nguyên, bool).
    for vi_tri_sai in [0, -1, 7, "abc", True]:
        _assert_raises_value_error(lambda p=vi_tri_sai: ds.insert_at(p, "KH999"), "1 đến 6")
    for vi_tri_sai in [0, -2, 6, "xyz", False]:
        _assert_raises_value_error(lambda p=vi_tri_sai: ds.remove_at(p), "1 đến 5")

    # Bẫy 5: Hủy khi danh sách trống.
    ds_rong = PreorderList()
    _assert_raises_value_error(lambda: ds_rong.remove_at(1), "trống")


def muc_6_chay_tu_dong_main_cli() -> None:
    """Mục 6: Chạy tự động main.py với kịch bản gồm cả thao tác đúng và mọi bẫy dữ liệu."""
    duong_dan_main = Path(__file__).resolve().parent / "main.py"

    # Kịch bản gõ lệnh liên tiếp vào stdin của main.py:
    cac_lenh = [
        # 1. Xem toàn bộ danh sách mẫu (5 khách)
        "1", "1",
        # 2. Xem trang cuối từ vị trí 4 (chỉ có 2 khách - Bẫy 3)
        "1", "2", "4",
        # 3. Xem trang với vị trí sai: 0, 9, abc (Bẫy 4 - giới hạn 1 đến 5)
        "1", "2", "0",
        "1", "2", "9",
        "1", "2", "abc",
        # 4. Menu phụ sai: x (Bẫy 5)
        "1", "x",
        # 5. Khách đặt cọc: kh106 -> KH106, vị trí 6
        "2", "kh106",
        # 6. Đặt cọc sai: trùng mã kh106, mã sai dạng abc (Bẫy 5)
        "2", "kh106",
        "2", "abc",
        # 7. Chèn đầu (vị trí 1 -> KH200, n=7) & chèn cuối (vị trí 8 -> KH201, n=8)
        "3", "KH200", "1",
        "3", "KH201", "8",
        # 8. Đặt cọc sau khi chèn cuối -> KH202 phải ở vị trí 9 (Bẫy 1)
        "2", "KH202",
        # 9. Chèn ưu tiên với mã sai & mã trùng -> báo lỗi mã ngay, không hỏi vị trí (Bẫy 5)
        "3", "123",
        "3", "KH101",
        # 10. Chèn ưu tiên với vị trí sai: 0, xyz (Bẫy 4 - giới hạn 1 đến 10)
        "3", "KH203", "0",
        "3", "KH203", "xyz",
        # 11. Hủy khách cuối (vị trí 9 -> KH202, n=8) rồi đặt cọc KH204 -> vị trí 9 (Bẫy 1)
        "4", "9",
        "2", "KH204",
        # 12. Hủy với vị trí sai: 0, abc (Bẫy 4 - giới hạn 1 đến 9)
        "4", "0",
        "4", "abc",
        # 13. Hủy hết toàn bộ 9 khách về danh sách trống (Bẫy 2)
        "4", "1",
        "4", "1",
        "4", "1",
        "4", "1",
        "4", "1",
        "4", "1",
        "4", "1",
        "4", "1",
        "4", "1",
        # 14. Thao tác khi danh sách trống (Bẫy 5)
        "4",
        "1", "2",
        "1", "1",
        # 15. Chèn vào danh sách trống (Bẫy 2) rồi đặt cọc tiếp và xem toàn bộ
        "3", "KH300", "1",
        "2", "KH301",
        "1", "1",
        # 16. Menu chính sai rồi thoát
        "9",
        "5",
    ]

    du_lieu_nhap = "\n".join(cac_lenh) + "\n"
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    tien_trinh = subprocess.run(
        [sys.executable, str(duong_dan_main)],
        input=du_lieu_nhap,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=15,
        check=False,
    )

    assert tien_trinh.returncode == 0, (
        f"main.py thoát với mã lỗi {tien_trinh.returncode}.\nSTDERR:\n{tien_trinh.stderr}"
    )
    assert not tien_trinh.stderr.strip(), f"main.py phát sinh stderr:\n{tien_trinh.stderr}"

    ket_qua = tien_trinh.stdout

    # Kiểm tra các thông báo chuẩn đúng từng chữ theo đề và theo mọi bẫy dữ liệu.
    cac_chuoi_bat_buoc = [
        "===== CELLPHONES - ĐẶT CỌC TRƯỚC =====",
        "1. Toàn bộ  2. Một trang 3 khách",
        "KH101 -> KH102 -> KH103 -> KH104 -> KH105 -> None",
        "Tổng: 5 khách",
        "4. KH104\n5. KH105",
        "Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến 5.",
        "Lựa chọn không hợp lệ.",
        "Đã nhận cọc của KH106, vị trí 6.",
        "Mã khách KH106 đã tồn tại trong danh sách.",
        "Mã khách không hợp lệ (đúng dạng: KH theo sau là ít nhất 3 chữ số, ví dụ KH106).",
        "Đã chèn khách ưu tiên KH200 vào vị trí 1.",
        "Đã chèn khách ưu tiên KH201 vào vị trí 8.",
        "Đã nhận cọc của KH202, vị trí 9.",
        "Mã khách KH101 đã tồn tại trong danh sách.",
        "Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến 10.",
        "Đã hủy suất của KH202 tại vị trí 9.",
        "Đã nhận cọc của KH204, vị trí 9.",
        "Vị trí không hợp lệ. Vui lòng nhập số nguyên từ 1 đến 9.",
        "Danh sách đang trống, không có suất để hủy.",
        "Danh sách đang trống.",
        "Tổng: 0 khách",
        "Đã chèn khách ưu tiên KH300 vào vị trí 1.",
        "Đã nhận cọc của KH301, vị trí 2.",
        "KH300 -> KH301 -> None",
        "Tổng: 2 khách",
        "Đã thoát chương trình.",
    ]

    for chuoi in cac_chuoi_bat_buoc:
        assert chuoi in ket_qua, f"Không tìm thấy thông báo mong đợi:\n  {chuoi!r}"


def main() -> None:
    """Chạy toàn bộ 6 mục kiểm thử và in báo cáo kết quả."""
    _configure_utf8_stdout()

    cac_muc: List[Tuple[str, Callable[[], None]]] = [
        ("Mục 1: Khởi tạo, to_text, get và không dùng list lưu trữ", muc_1_khoi_tao_va_cau_truc),
        ("Mục 2: Chèn khách ưu tiên & đặt cọc (Bẫy 1, Bẫy 2)", muc_2_chen_va_dat_coc_bay_1_2),
        ("Mục 3: Hủy suất theo vị trí (Bẫy 1, Bẫy 2)", muc_3_huy_suat_bay_1_2),
        ("Mục 4: Xem danh sách theo trang 3 khách (Bẫy 3)", muc_4_phan_trang_bay_3),
        ("Mục 5: Bẫy dữ liệu đầu vào (Bẫy 4, Bẫy 5)", muc_5_bay_du_lieu_dau_vao_bay_4_5),
        ("Mục 6: Chạy tự động main.py và kiểm tra thông báo CLI", muc_6_chay_tu_dong_main_cli),
    ]

    so_muc_dat = 0
    for ten_muc, ham_kiem_tra in cac_muc:
        try:
            ham_kiem_tra()
            print(f"[ĐẠT] {ten_muc}")
            so_muc_dat += 1
        except Exception as loi:
            print(f"[KHÔNG ĐẠT] {ten_muc}")
            print(f"    Chi tiết: {loi}")

    print(f"\nKết quả: Đạt {so_muc_dat}/{len(cac_muc)} mục.")
    if so_muc_dat != len(cac_muc):
        sys.exit(1)


if __name__ == "__main__":
    main()
