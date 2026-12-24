# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Lựa chọn `1` (không nhập thêm) | Mỗi bưu cục một dòng `<số thứ tự>. <tên>: <số bưu phẩm> bưu phẩm`, ví dụ `1. Cầu Giấy: 3 bưu phẩm`, `2. Hà Đông: 2 bưu phẩm` | Bưu cục rỗng vẫn in `0 bưu phẩm`; không có bưu cục thì không in dòng nào |
| 2. Nhận bưu phẩm | Lựa chọn `2`; `office_text` (str), `code` (str), `time_text` (str) | Chuẩn hóa mã thành chữ in hoa, thêm `(giờ, mã)` vào cuối bưu cục được chọn; in `Đã nhận <mã> tại bưu cục <tên>`; hàm trả `(mã, tên bưu cục)` | In `Lỗi: <thông báo>` theo đúng thứ tự kiểm tra: `Bưu cục phải từ 1 đến <k>` → `Mã bưu phẩm phải có dạng VP và 4 chữ số` → `Mã bưu phẩm đã có: <mã>` → `Giờ phải có dạng HH:MM từ 06:00 đến 21:00` → `Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)` |
| 3. Xem bảng kê chung | Lựa chọn `3` (không nhập thêm) | `merge_all(offices)` trả `(list mới, tổng số phép so sánh)`; in từng dòng `k. HH:MM \| VPxxxx` rồi in `Tổng <n> bưu phẩm, <c> phép so sánh` | Không có bưu cục hoặc mọi bưu cục rỗng: không in dòng bưu phẩm nào, in `Tổng 0 bưu phẩm, 0 phép so sánh`; một bưu cục: vẫn trả list mới (không phải chính list của bưu cục), 0 phép so sánh |
| 4. Xem bưu phẩm trong khung giờ | Lựa chọn `4`; `start_text`, `end_text` (str) | `in_window(offices, start, end)` dựng bảng kê chung rồi lọc `start <= giờ <= end` (tính cả hai đầu); có kết quả thì in `k. HH:MM \| VPxxxx` | Không có bưu phẩm trong khung: `Không có bưu phẩm trong khung giờ này`; giờ sai dạng/ngoài 06:00–21:00: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`; khung ngược: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc` |
| 5. Thoát | Lựa chọn `5` | In `Tạm biệt!` và kết thúc chương trình | Lựa chọn khác `1`–`5` (kể cả rỗng hoặc chữ): in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi quay lại menu, không dừng chương trình |

**Các bẫy dữ liệu và cách xử lý**

- **Bẫy 1 — Cùng giờ ở nhiều bưu cục:** `VP1001` (Cầu Giấy) và `VP1002` (Hà Đông) cùng `07:10`; khi trộn, `<=` lấy phần tử bên trái nên `VP1001` đứng trước `VP1002`.
- **Bẫy 2 — Bưu cục rỗng và chỉ một bưu cục:** `merge_all([])` và `merge_all([("A", []), ("B", [])])` trả `([], 0)`; một bưu cục thì `merge_two([], list_bưu_cục)` chép sang list mới nên `out == list_bưu_cục` nhưng `out is not list_bưu_cục`.
- **Bẫy 3 — Không sửa dữ liệu:** `merge_two` và `merge_all` chỉ đọc các tuple trong bưu cục và tạo list mới; `offices` và từng list bưu cục giữ nguyên sau khi in bảng kê.
- **Bẫy 4 — Thứ tự kiểm tra lỗi:** `add_parcel` kiểm tra bưu cục trước; nếu bưu cục sai (ví dụ `"9"` hoặc `"x"`) thì báo `Bưu cục phải từ 1 đến 3` ngay, không kiểm tra mã/giờ dù chúng cũng sai.
- **Bẫy 5 — Trung tâm lớn:** 20 bưu cục × 2.000 bưu phẩm = 40.000 bưu phẩm; `bang_ke.py` chỉ dùng phép trộn tự viết, không gọi `sort()` hay `sorted()`. Với 20 bưu cục, tổng số phép so sánh cỡ vài trăm nghìn nên chạy xong trong dưới 3 giây.

## 2. Luồng chương trình

```text
BẮT ĐẦU
  offices ← make_offices()          # 3 bưu cục mẫu, mỗi bưu cục đã xếp theo giờ
  LẶP VÔ HẠN:
      show_menu()                   # in tiêu đề và 5 chức năng
      choice ← input("Chọn chức năng (1-5): ").strip()
      NẾU choice == "5":
          in "Tạm biệt!"
          KẾT THÚC
      NẾU choice == "1":
          VỚI index, (tên, ds_bưu_phẩm) trong offices (đánh số từ 1):
              in "{index}. {tên}: {len(ds_bưu_phẩm)} bưu phẩm"
      NẾU choice == "2":
          office_text ← input("Bưu cục số: ")
          code        ← input("Mã bưu phẩm: ")
          time_text   ← input("Giờ nhận (HH:MM): ")
          THỬ:
              (mã, tên_bưu_cục) ← add_parcel(offices, office_text, code, time_text)
              in "Đã nhận {mã} tại bưu cục {tên_bưu_cục}"
          BẮT ValueError lỗi:
              in "Lỗi: {lỗi}"
      NẾU choice == "3":
          (rows, comparisons) ← merge_all(offices)
          show_rows(rows)
          in "Tổng {len(rows)} bưu phẩm, {comparisons} phép so sánh"
      NẾU choice == "4":
          start_text ← input("Giờ bắt đầu (HH:MM): ")
          end_text   ← input("Giờ kết thúc (HH:MM): ")
          THỬ:
              rows ← in_window(offices, start_text, end_text)
              NẾU rows rỗng: in "Không có bưu phẩm trong khung giờ này"
              NGƯỢC LẠI: show_rows(rows)
          BẮT ValueError lỗi:
              in "Lỗi: {lỗi}"
      NGƯỢC LẠI (mọi choice khác "1".."5"):
          in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
      # quay lại đầu vòng lặp để in menu và đọc lựa chọn tiếp theo
```

**Luồng của `add_parcel(offices, office_text, code, time_text)`** — kiểm tra đúng thứ tự, dừng ở lỗi đầu tiên:

1. Bỏ khoảng trắng hai đầu `office_text`; nếu không phải chữ số hoặc số ngoài `1..len(offices)` → `ValueError("Bưu cục phải từ 1 đến <k>")`. Lưu ý `" 2 "` hợp lệ, còn `"0"`, `"4"` (khi có 3 bưu cục), `"x"`, `""` đều lỗi.
2. Bỏ khoảng trắng hai đầu `code`, đổi thành chữ in hoa; phải có đúng dạng `VP` + 4 chữ số → nếu không: `ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")`.
3. Quét toàn bộ bưu phẩm của mọi bưu cục; nếu mã đã tồn tại (so sau khi đổi chữ hoa) → `ValueError("Mã bưu phẩm đã có: <mã>")`.
4. Gọi `check_time(time_text)`; sai dạng hoặc ngoài `06:00`–`21:00` → `ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")`.
5. So giờ với bưu phẩm cuối của bưu cục được chọn: nếu danh sách không rỗng và giờ mới nhỏ hơn giờ cuối → `ValueError("Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)")`.
6. Hợp lệ: thêm `(giờ đã chuẩn hóa, mã đã chuẩn hóa)` vào cuối list của bưu cục (giữ list luôn đã xếp) và trả `(mã, tên bưu cục)`.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### 3.1. Giải thuật `merge_two(left, right)`

- Dùng hai chỉ số `i` (duyệt `left`) và `j` (duyệt `right`), list kết quả `merged` rỗng, bộ đếm `comparisons = 0`.
- Khi cả hai bên còn phần tử: tăng `comparisons` thêm 1 rồi so `left[i][0] <= right[j][0]` (so giờ nhận). Nếu đúng, chép `left[i]` vào `merged` và tăng `i`; nếu sai, chép `right[j]` vào `merged` và tăng `j`.
- Khi một bên hết: chép nốt phần còn lại của bên kia vào `merged` bằng vòng lặp, **không** tăng `comparisons`.
- Trả `(merged, comparisons)`. `merged` luôn là list mới; các tuple bưu phẩm chỉ được chép tham chiếu (tuple bất biến) nên không sửa dữ liệu gốc.

### 3.2. Giải thuật `merge_all(offices)`

- Khởi tạo `merged = []`, `total_comparisons = 0`.
- Với từng cặp `(tên, parcels)` trong `offices` theo đúng thứ tự: gọi `merge_two(merged, parcels)`; gán lại `merged` bằng list mới nhận được và cộng số phép so sánh vào `total_comparisons`.
- Trả `(merged, total_comparisons)`.

### 3.3. Lưu đồ

```text
merge_two(left, right):
  ┌────────────────────────────────────────────┐
  │ BẮT ĐẦU: merged ← []; i ← 0; j ← 0;        │
  │          comparisons ← 0                   │
  └──────────────────────┬─────────────────────┘
                         ▼
                 ┌───────────────────┐   Không   ┌──────────────────────────────┐
          ┌─────►│ i < len(left) và  │──────────►│ Chép phần còn lại của left  │
          │      │ j < len(right)?   │           │ (nếu i còn) rồi của right    │
          │      └─────────┬─────────┘           │ (nếu j còn), không so sánh   │
          │                │ Có                  └───────────────┬──────────────┘
          │                ▼                                     ▼
          │      ┌───────────────────────────┐      ┌──────────────────────────────┐
          │      │ comparisons ← comparisons │      │ Trả (merged, comparisons)    │
          │      │ + 1                       │      └──────────────────────────────┘
          │      │ left[i][0] <= right[j][0]?│
          │      └──────┬─────────────┬──────┘
          │         Có  │             │ Không
          │             ▼             ▼
          │   ┌──────────────┐  ┌──────────────┐
          │   │ chép left[i] │  │ chép right[j]│
          │   │ i ← i + 1    │  │ j ← j + 1    │
          │   └──────┬───────┘  └──────┬───────┘
          └──────────┴─────────────────┘

merge_all(offices):
  ┌────────────────────────────────────────────┐
  │ BẮT ĐẦU: merged ← []; total ← 0            │
  └──────────────────────┬─────────────────────┘
                         ▼
                ┌────────────────────┐   Không   ┌──────────────────────────────┐
         ┌─────►│ Còn bưu cục chưa   │──────────►│ Trả (merged, total)          │
         │      │ trộn?              │           └──────────────────────────────┘
         │      └─────────┬──────────┘
         │                │ Có (lấy bưu cục kế tiếp: tên, parcels)
         │                ▼
         │      ┌────────────────────────────────┐
         │      │ (merged, c) ← merge_two(       │
         │      │       merged, parcels)         │
         │      │ total ← total + c              │
         │      └───────────────┬────────────────┘
         └──────────────────────┘
```

### 3.4. Chạy tay trên dữ liệu mẫu

Dữ liệu `make_offices()`:

- **Cầu Giấy:** `(07:10, VP1001)`, `(08:40, VP1004)`, `(10:05, VP1007)`
- **Hà Đông:** `(07:10, VP1002)`, `(09:00, VP1005)`
- **Long Biên:** `(06:55, VP1003)`, `(08:40, VP1006)`, `(11:30, VP1008)`

**Lần 1 — trộn Cầu Giấy vào kết quả rỗng `[]`:** `merge_two([], Cầu Giấy)` không vào vòng so sánh (một bên rỗng), chỉ chép 3 bưu phẩm của Cầu Giấy.

- Sau bưu cục 1: `[VP1001(07:10), VP1004(08:40), VP1007(10:05)]`, số phép so sánh lần này **0**, tổng **0**.

**Lần 2 — trộn Hà Đông vào kết quả trên (4 phép so sánh):**

| Bước | So sánh | Kết quả | Chép vào `merged` |
|---|---|---|---|
| 1 | `07:10 (VP1001) <= 07:10 (VP1002)` → đúng | 1 | `VP1001` (Cầu Giấy) |
| 2 | `08:40 (VP1004) <= 07:10 (VP1002)` → sai | 2 | `VP1002` (Hà Đông) |
| 3 | `08:40 (VP1004) <= 09:00 (VP1005)` → đúng | 3 | `VP1004` (Cầu Giấy) |
| 4 | `10:05 (VP1007) <= 09:00 (VP1005)` → sai | 4 | `VP1005` (Hà Đông) |
| Hết Hà Đông | chép nốt `10:05 VP1007` (Cầu Giấy), không so sánh thêm | — | `VP1007` |

- Sau bưu cục 2: `[VP1001(07:10), VP1002(07:10), VP1004(08:40), VP1005(09:00), VP1007(10:05)]`, lần này **4** phép so sánh, tổng **4**.

**Lần 3 — trộn Long Biên vào kết quả trên (7 phép so sánh):**

| Bước | Phần tử bên trái (kết quả) | Phần tử bên phải (Long Biên) | So sánh | Chép |
|---|---|---|---|---|
| 1 | `07:10 VP1001` | `06:55 VP1003` | `07:10 <= 06:55` sai | `VP1003` |
| 2 | `07:10 VP1001` | `08:40 VP1006` | `07:10 <= 08:40` đúng | `VP1001` |
| 3 | `07:10 VP1002` | `08:40 VP1006` | `07:10 <= 08:40` đúng | `VP1002` |
| 4 | `08:40 VP1004` | `08:40 VP1006` | `08:40 <= 08:40` đúng (cùng giờ lấy trái) | `VP1004` |
| 5 | `09:00 VP1005` | `08:40 VP1006` | `09:00 <= 08:40` sai | `VP1006` |
| 6 | `09:00 VP1005` | `11:30 VP1008` | `09:00 <= 11:30` đúng | `VP1005` |
| 7 | `10:05 VP1007` | `11:30 VP1008` | `10:05 <= 11:30` đúng | `VP1007` |
| Hết Long Biên | — | — | chép nốt `VP1008` | `VP1008` |

- Sau bưu cục 3 (kết quả cuối): `[VP1003(06:55), VP1001(07:10), VP1002(07:10), VP1004(08:40), VP1006(08:40), VP1005(09:00), VP1007(10:05), VP1008(11:30)]`, lần này **7** phép so sánh, tổng **0 + 4 + 7 = 11** phép so sánh.

## 4. Quy định cùng giờ

- Trong `merge_two`, khi hai bưu phẩm cùng giờ, điều kiện `left[i][0] <= right[j][0]` cho kết quả **đúng**, nên phần tử bên `left` được chép trước. Nếu dùng `<` thì phần tử bên `right` sẽ chen lên trước khi cùng giờ, sai quy định.
- Trong `merge_all`, `left` là kết quả tích lũy của các bưu cục đứng trước, `right` là bưu cục đang xét ở phía sau. Vì vậy mọi bưu phẩm cùng giờ của bưu cục đứng trước luôn được đưa vào trước bưu phẩm của bưu cục đứng sau.
- Thứ tự trộn lần lượt theo đúng thứ tự bưu cục trong `offices`, kết hợp `<=`, tạo tính ổn định: hai bưu phẩm cùng giờ trong cùng một bưu cục giữ nguyên thứ tự tương đối ban đầu (chỉ số `i` tăng dần); hai bưu phẩm cùng giờ ở hai bưu cục khác nhau thì bưu cục đứng trước đi trước (ví dụ `VP1001` cùng `07:10` với `VP1002` nhưng Cầu Giấy đứng trước Hà Đông nên `VP1001` đứng trước). Kết quả này được bảo toàn qua các lần trộn tiếp theo vì bưu phẩm đã nằm trong `left`.

## 5. Chi phí khi có k bưu cục

Giả sử có `k` bưu cục, mỗi bưu cục có `m` bưu phẩm (tổng `k·m` bưu phẩm).

- **Số phần tử được chép qua các lần trộn lần lượt:** lần trộn bưu cục thứ `i` (i = 1..k) phải chép toàn bộ kết quả đang có `(i-1)·m` phần tử và `m` phần tử của bưu cục mới, tức chép `i·m` phần tử. Tổng số lần chép phần tử là

  `m·(1 + 2 + ... + k) = m·k·(k+1)/2 ≈ k²·m/2` (cỡ `k²·m/2`).

- **Số phép so sánh:** lần trộn thứ `i` (từ i = 2 vì lần đầu trộn với list rỗng không so sánh) tốn tối đa `(i-1)·m + m - 1 = i·m - 1` phép so sánh, nên tổng tối đa xấp xỉ `m·k·(k+1)/2 - m` cũng là `O(k²·m)`. Với `k = 20`, `m = 2.000`: số lần chép là `2000·20·21/2 = 420.000`, chỉ vài trăm nghìn phép so sánh, chạy dễ dàng dưới 3 giây.
- **Cách trộn khác tốn ít hơn (chỉ mô tả, không cài đặt):**
  1. **Trộn cân bằng theo cây (chia để trị):** ghép từng cặp bưu cục thành các kết quả trung gian, rồi ghép từng cặp kết quả ở tầng tiếp theo cho đến khi còn một bảng kê. Mỗi bưu phẩm chỉ bị chép/so sánh `O(log k)` lần, tổng còn `O(k·m·log k)` thay vì `O(k²·m)`.
  2. **Trộn nhiều đường bằng hàng đợi ưu tiên (k-way merge):** đưa bưu phẩm đầu tiên của mỗi bưu cục vào min-heap; mỗi bước lấy phần tử nhỏ nhất (cùng giờ ưu tiên bưu cục đứng trước) rồi đẩy phần tử kế tiếp của bưu cục đó vào heap. Mỗi bưu phẩm vào/ra heap một lần với chi phí `O(log k)`, tổng `O(k·m·log k)` và chỉ tốn `O(k)` bộ nhớ phụ cho heap.
