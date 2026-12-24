"""Chương trình menu dòng lệnh bảng kê bưu phẩm Viettel Post. Chạy: python main.py"""
from bang_ke import make_offices, add_parcel, merge_all, in_window


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETTEL POST - BẢNG KÊ BƯU PHẨM =====")
    print("1. Xem các bưu cục")
    print("2. Nhận bưu phẩm")
    print("3. Xem bảng kê chung")
    print("4. Xem bưu phẩm trong khung giờ")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. 06:55 | VP1003"."""
    for k, (time, code) in enumerate(rows, 1):
        print("%d. %s | %s" % (k, time, code))


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    # Dữ liệu mẫu gồm 3 bưu cục, mỗi bưu cục có list bưu phẩm đã xếp theo giờ.
    offices = make_offices()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "5":
            # Thoát chương trình.
            print("Tạm biệt!")
            return

        if choice == "1":
            # Xem các bưu cục: in số thứ tự, tên và số bưu phẩm hiện có của từng bưu cục.
            for index, (office_name, parcels) in enumerate(offices, 1):
                print("%d. %s: %d bưu phẩm" % (index, office_name, len(parcels)))
        elif choice == "2":
            # Nhận bưu phẩm: đọc đủ ba dữ liệu rồi để add_parcel kiểm tra theo đúng thứ tự đề bài.
            office_text = input("Bưu cục số: ")
            code = input("Mã bưu phẩm: ")
            time_text = input("Giờ nhận (HH:MM): ")
            try:
                received_code, office_name = add_parcel(offices, office_text, code, time_text)
                print("Đã nhận %s tại bưu cục %s" % (received_code, office_name))
            except ValueError as error:
                print("Lỗi: %s" % error)
        elif choice == "3":
            # Xem bảng kê chung: in từng bưu phẩm rồi in tổng số bưu phẩm và phép so sánh.
            rows, comparisons = merge_all(offices)
            show_rows(rows)
            print("Tổng %d bưu phẩm, %d phép so sánh" % (len(rows), comparisons))
        elif choice == "4":
            # Xem bưu phẩm trong khung giờ (tính cả hai đầu).
            start_text = input("Giờ bắt đầu (HH:MM): ")
            end_text = input("Giờ kết thúc (HH:MM): ")
            try:
                rows = in_window(offices, start_text, end_text)
                if rows:
                    show_rows(rows)
                else:
                    print("Không có bưu phẩm trong khung giờ này")
            except ValueError as error:
                print("Lỗi: %s" % error)
        else:
            # Lựa chọn không phải số 1-5 (kể cả để trống hay nhập chữ): thông báo rồi lặp lại menu.
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
