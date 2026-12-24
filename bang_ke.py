"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    # 1. Kiểm tra số bưu cục: bỏ khoảng trắng hai đầu, chỉ nhận chữ số trong khoảng 1..len(offices).
    raw_office = office_text.strip() if isinstance(office_text, str) else ""
    office_count = len(offices)
    if not (raw_office.isascii() and raw_office.isdigit()):
        raise ValueError("Bưu cục phải từ 1 đến %d" % office_count)
    office_index = int(raw_office)
    if office_index < 1 or office_index > office_count:
        raise ValueError("Bưu cục phải từ 1 đến %d" % office_count)

    # 2. Kiểm tra mã bưu phẩm: dạng VP + 4 chữ số, không phân biệt hoa thường; chuẩn hóa về chữ in hoa.
    raw_code = code.strip() if isinstance(code, str) else ""
    normalized_code = raw_code.upper()
    if not (len(normalized_code) == 6 and normalized_code[:2] == "VP"
            and normalized_code[2:].isascii() and normalized_code[2:].isdigit()):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")

    # 3. Kiểm tra trùng mã trên mọi bưu cục (so sau khi đã chuẩn hóa chữ hoa).
    for _, parcels in offices:
        for _, existing_code in parcels:
            if existing_code.upper() == normalized_code:
                raise ValueError("Mã bưu phẩm đã có: %s" % normalized_code)

    # 4. Kiểm tra giờ nhận theo đúng dạng HH:MM trong khung 06:00-21:00.
    normalized_time = check_time(time_text)

    # 5. Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục được chọn.
    office_name, parcels = offices[office_index - 1]
    if parcels and normalized_time < parcels[-1][0]:
        raise ValueError("Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (%s)" % parcels[-1][0])

    # 6. Thêm bưu phẩm vào cuối danh sách đã xếp của bưu cục rồi trả (mã, tên bưu cục).
    parcels.append((normalized_time, normalized_code))
    return normalized_code, office_name


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    i = 0
    j = 0
    comparisons = 0
    len_left = len(left)
    len_right = len(right)
    # So sánh hai phần tử đầu còn lại; dùng <= để phần tử bên trái đi trước khi cùng giờ.
    while i < len_left and j < len_right:
        comparisons += 1
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    # Chép phần còn lại của một bên, không phát sinh thêm phép so sánh.
    while i < len_left:
        merged.append(left[i])
        i += 1
    while j < len_right:
        merged.append(right[j])
        j += 1
    return merged, comparisons


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    merged = []
    total_comparisons = 0
    # Trộn lần lượt từng bưu cục theo đúng thứ tự trong offices; merge_two luôn trả list mới.
    for _, parcels in offices:
        merged, comparisons = merge_two(merged, parcels)
        total_comparisons += comparisons
    return merged, total_comparisons


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    # Kiểm tra giờ bắt đầu, giờ kết thúc theo đúng dạng HH:MM trong khung 06:00-21:00.
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    # Khung giờ ngược (bắt đầu muộn hơn kết thúc) là lỗi dữ liệu.
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    # Dựng bảng kê chung rồi lọc các bưu phẩm nằm trong [start, end], tính cả hai đầu.
    merged, _ = merge_all(offices)
    return [(time, code) for time, code in merged if start_time <= time <= end_time]
