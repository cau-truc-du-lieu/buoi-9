"""Bộ kiểm thử tự động gồm 6 mục cho module Viettel Post Waiting Line CLI."""

import ast
import os
import subprocess
import sys
from pathlib import Path

from hang_cho import Node, WaitingLine, make_line, normalize_ticket, to_text

BASE_DIR = Path(__file__).resolve().parent


def configure_utf8_stdout() -> None:
    """Đảm bảo in tiếng Việt không lỗi mã hóa trên Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def test_muc_1_khoi_tao_va_cau_truc() -> None:
    """Mục 1: Kiểm tra make_line(), to_text(), không dùng list và không gọi input/print."""
    line = make_line()
    assert line.to_text() == "VP001 -> VP002 -> VP003 -> VP004 -> None"
    assert to_text(line.head) == "VP001 -> VP002 -> VP003 -> VP004 -> None"
    assert len(line) == 4
    assert not line.is_empty()
    assert isinstance(line.head, Node) and line.head.value == "VP001"
    assert isinstance(line.tail, Node) and line.tail.value == "VP004"
    assert line.tail.next is None

    # Kiểm tra WaitingLine không lưu dữ liệu bằng list Python
    for attr_name, attr_val in vars(line).items():
        assert not isinstance(attr_val, list), (
            f"Thuộc tính '{attr_name}' của WaitingLine không được là list"
        )

    # Kiểm tra mã nguồn hang_cho.py không gọi input() hoặc print()
    source_code = (BASE_DIR / "hang_cho.py").read_text(encoding="utf-8")
    tree = ast.parse(source_code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in {"input", "print"}, (
                f"hang_cho.py không được gọi {node.func.id}()"
            )


def test_muc_2_lay_so_va_goi_khach() -> None:
    """Mục 2: Kiểm tra FIFO lấy số ở tail, gọi khách ở head, không dùng lại số cũ."""
    line = make_line()
    assert line.remove_first() == "VP001"
    assert line.to_text() == "VP002 -> VP003 -> VP004 -> None"
    assert len(line) == 3

    new_ticket = line.take_number()
    assert new_ticket == "VP005"
    assert line.to_text() == "VP002 -> VP003 -> VP004 -> VP005 -> None"
    assert len(line) == 4
    assert line.tail is not None and line.tail.value == "VP005"

    # Bỏ về VP005 rồi lấy số tiếp phải ra VP006 (không dùng lại VP005)
    assert line.remove("VP005") is True
    assert line.take_number() == "VP006"
    assert line.to_text() == "VP002 -> VP003 -> VP004 -> VP006 -> None"


def test_muc_3_bay_1_khach_cuoi_bo_ve() -> None:
    """Mục 3: Bẫy 1 — Xóa nút tail phải lùi tail để khách lấy số sau không bị mất."""
    line = make_line()
    assert line.remove("VP004") is True
    assert line.tail is not None and line.tail.value == "VP003"
    assert line.tail.next is None
    assert len(line) == 3

    # Cấp số mới sau khi khách cuối bỏ về
    next_ticket = line.take_number()
    assert next_ticket == "VP005"
    assert line.to_text() == "VP001 -> VP002 -> VP003 -> VP005 -> None"
    assert line.tail is not None and line.tail.value == "VP005"
    assert line.find_position("VP005") == 4
    assert len(line) == 4


def test_muc_4_bay_2_va_3_goi_het_khach_va_hang_rong() -> None:
    """Mục 4: Bẫy 2 & Bẫy 3 — Gọi hết khách về None, rỗng ném IndexError đúng thông báo."""
    line = make_line()
    called = []
    for _ in range(4):
        called.append(line.remove_first())
    assert called == ["VP001", "VP002", "VP003", "VP004"]

    # Bẫy 2: cả head và tail đều phải là None
    assert line.head is None
    assert line.tail is None
    assert line.is_empty() is True
    assert len(line) == 0
    assert line.to_text() == "None"

    # Bẫy 3: gọi khách khi rỗng báo đúng thông báo IndexError
    try:
        line.remove_first()
        raise AssertionError("Phải ném IndexError khi hàng rỗng")
    except IndexError as exc:
        assert str(exc) == "danh sách rỗng, không có phần tử để lấy"

    # Sau khi rỗng, lấy số mới vẫn đúng (VP005) và head == tail
    ticket = line.take_number()
    assert ticket == "VP005"
    assert line.head is not None and line.head.value == "VP005"
    assert line.tail is line.head
    assert len(line) == 1


def test_muc_5_tra_vi_tri_va_bien_remove() -> None:
    """Mục 5: Kiểm tra find_position, normalize_ticket và mọi trường hợp biên của remove."""
    # Kiểm tra chuẩn hóa số thứ tự
    assert normalize_ticket("vp003") == "VP003"
    assert normalize_ticket("  Vp012 ") == "VP012"
    assert normalize_ticket("VP1000") == "VP1000"
    assert normalize_ticket("003") is None
    assert normalize_ticket("VP03") is None
    assert normalize_ticket("VPabc") is None
    assert normalize_ticket("") is None

    # Trường hợp biên 1: remove trên hàng rỗng
    empty_line = WaitingLine()
    assert empty_line.remove("VP001") is False
    assert empty_line.find_position("VP001") == -1

    # Trường hợp biên 2: remove trên hàng có đúng 1 node
    single_line = WaitingLine()
    single_line.take_number()  # VP001
    assert single_line.remove("vp001") is True
    assert single_line.head is None and single_line.tail is None
    assert len(single_line) == 0

    # Trường hợp biên 3, 4, 5, 6: trúng head, trúng giữa, trúng tail, không có
    line = make_line()  # VP001 -> VP002 -> VP003 -> VP004
    assert line.find_position("vp003") == 3
    assert line.find_position("VP999") == -1
    assert line.find_position("sai_dang") == -1

    # Không có trong hàng
    assert line.remove("VP999") is False
    assert len(line) == 4

    # Trúng giữa (VP003)
    assert line.remove("vp003") is True
    assert line.to_text() == "VP001 -> VP002 -> VP004 -> None"
    assert line.head is not None and line.head.value == "VP001"
    assert line.tail is not None and line.tail.value == "VP004"

    # Trúng head (VP001)
    assert line.remove("VP001") is True
    assert line.to_text() == "VP002 -> VP004 -> None"
    assert line.head is not None and line.head.value == "VP002"
    assert line.tail is not None and line.tail.value == "VP004"

    # Trúng tail (VP004)
    assert line.remove("VP004") is True
    assert line.to_text() == "VP002 -> None"
    assert line.head is not None and line.head is line.tail
    assert line.tail.value == "VP002"


def test_muc_6_chay_tu_dong_main_cli() -> None:
    """Mục 6: Tự chạy main.py với chuỗi thao tác gồm cả dữ liệu sai và kiểm tra output."""
    scripted_inputs = "\n".join(
        [
            "1",        # Xem hàng chờ: VP001..VP004 (4 khách)
            "3",        # Gọi VP001
            "2",        # Lấy số VP005 (phía trước có 3 khách)
            "4",        # Tra vị trí: vp003 -> vị trí 2, còn 1 khách phía trước
            "vp003",
            "4",        # Tra sai dạng
            "abc",
            "4",        # Tra không có trong hàng
            "VP999",
            "5",        # Khách cuối VP005 bỏ về (Bẫy 1)
            "vp005",
            "2",        # Lấy số VP006 sau khi khách cuối bỏ về
            "1",        # Xem hàng chờ: VP002 -> VP003 -> VP004 -> VP006 -> None
            "5",        # Bỏ về sai dạng
            "123",
            "5",        # Bỏ về không có trong hàng
            "VP099",
            "9",        # Menu sai
            "3",        # Gọi VP002
            "3",        # Gọi VP003
            "3",        # Gọi VP004
            "3",        # Gọi VP006 (hàng thành rỗng - Bẫy 2)
            "3",        # Gọi khi hàng trống (Bẫy 3)
            "2",        # Lấy số VP007 sau khi hàng từng trống
            "1",        # Xem hàng chờ: VP007 -> None
            "6",        # Thoát
        ]
    ) + "\n"

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    completed = subprocess.run(
        [sys.executable, str(BASE_DIR / "main.py")],
        input=scripted_inputs,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
        env=env,
    )

    assert completed.returncode == 0, (
        f"main.py kết thúc lỗi (exit={completed.returncode}): {completed.stderr}"
    )

    output = completed.stdout
    expected_snippets = [
        "===== VIETTEL POST - HÀNG CHỜ NHẬN HÀNG =====",
        "VP001 -> VP002 -> VP003 -> VP004 -> None",
        "Đang chờ: 4 khách",
        "Mời khách số VP001 đến quầy.",
        "Đã cấp số VP005. Phía trước có 3 khách.",
        "VP003 đang ở vị trí 2, còn 1 khách phía trước.",
        "Số thứ tự không hợp lệ. Vui lòng nhập theo dạng VP001.",
        "Không tìm thấy khách số VP999 trong hàng chờ.",
        "Khách số VP005 đã rời khỏi hàng chờ.",
        "Đã cấp số VP006. Phía trước có 3 khách.",
        "VP002 -> VP003 -> VP004 -> VP006 -> None",
        "Không tìm thấy khách số VP099 trong hàng chờ.",
        "Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6.",
        "Mời khách số VP006 đến quầy.",
        "Không còn khách trong hàng chờ.",
        "Đã cấp số VP007. Phía trước có 0 khách.",
        "VP007 -> None",
        "Đang chờ: 1 khách",
        "Cảm ơn bạn đã sử dụng hệ thống. Tạm biệt!",
    ]

    for snippet in expected_snippets:
        assert snippet in output, f"Thiếu thông báo mong đợi trong output CLI: {snippet!r}"


def main() -> None:
    configure_utf8_stdout()
    tests = [
        ("Mục 1 - Khởi tạo, to_text và ràng buộc cấu trúc", test_muc_1_khoi_tao_va_cau_truc),
        ("Mục 2 - Lấy số, gọi khách và không dùng lại số cũ", test_muc_2_lay_so_va_goi_khach),
        ("Mục 3 - Bẫy 1: Khách cuối bỏ về rồi lấy số mới", test_muc_3_bay_1_khach_cuoi_bo_ve),
        ("Mục 4 - Bẫy 2 & 3: Gọi hết khách và xử lý hàng rỗng", test_muc_4_bay_2_va_3_goi_het_khach_va_hang_rong),
        ("Mục 5 - Tra vị trí và các trường hợp biên của remove", test_muc_5_tra_vi_tri_va_bien_remove),
        ("Mục 6 - Chạy tự động main.py và kiểm tra thông báo", test_muc_6_chay_tu_dong_main_cli),
    ]

    passed = 0
    for title, test_fn in tests:
        try:
            test_fn()
            print(f"[ĐẠT] {title}")
            passed += 1
        except AssertionError as exc:
            print(f"[LỖI] {title}: {exc}")

    print(f"\nKết quả: {passed}/{len(tests)} mục đạt yêu cầu.")
    if passed != len(tests):
        sys.exit(1)


if __name__ == "__main__":
    main()
