# Phân tích và thiết kế: tra biển số ở cổng bãi xe

Quy ước: L là độ dài biển (7 hoặc 8 ký tự), N là số xe đã ghi.

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `is_valid_plate` | `plate`: `str` đã chuẩn hóa | `True` nếu đúng dạng 2 chữ số, 1 chữ cái A–Z, 4 hoặc 5 chữ số; ví dụ `"30A12345"` và `"30A1234"` | Bẫy 2: `"3OA11111"` (chữ O ở mã tỉnh), `"30A12"` (thiếu số), `"30AB12345"` (hai chữ cái), `"30A1234567"` (quá dài), `""` đều trả `False` |
| `add` | `raw`: `str` biển đọc được (nhiều kiểu viết), `vehicle`: `str` mã xe | `"Đã ghi 30A12345 -> XE1001"` | Bẫy 1: `"30a12345"` coi như `30A12345`, nếu đã có trả `"Biển số đã có: 30A12345 (XE1001)"`. Bẫy 2: sai dạng trả `"Biển số không hợp lệ: <raw>"` (in nguyên chuỗi đọc được), không ghi vào sổ |
| `find` | `raw`: `str` | Mã xe (`str`), ví dụ `"XE1001"` | Không có trong sổ hoặc sai dạng: `None`. Bẫy 1: mọi kiểu viết cho cùng kết quả |
| `find_similar` | `raw`: `str` (có thể sai dạng, vì ký tự đọc nhầm làm sai dạng) | `list[str]` các biển đã ghi khác biển đọc được đúng một ký tự và cặp ký tự đó thuộc `LOOK_ALIKE`, theo thứ tự vị trí từ trái sang phải. Ví dụ `["29D55510"]` | Bẫy 3: khác hai ký tự: `[]`. Bẫy 4: `290-555.10` cho `["29D55510"]`; `30A-123.47` (7 và 5 không thuộc cặp dễ nhầm) cho `[]`; biển giống hệt biển trong sổ cho `[]` |
| `gate_message` | `raw`: `str` | Có xe: `"Mở cổng: 30A12345 (XE1001)"`. Có gợi ý: `"Kiểm tra lại: 30AI2345 có thể là 30A12345 (XE1001)"` (nhiều gợi ý thì cách nhau bằng dấu phẩy và khoảng trắng) | Không có xe và không gợi ý được: `"Không có xe: 30A12347"`. Biển sai dạng như `29O-555.10` cũng ra `"Không có xe: 29O55510"` |

Các hàm không có ngoại lệ ra ngoài; biển rỗng được từ chối ở `add` và cho `None` / `Không có xe: ` ở các hàm tra.

## 2. Chạy tay find_similar("30A-123.4S")

Sổ dùng để chạy tay: `30A12345` (XE1001), `51F88812` (XE1002), `30A12346` (XE1003), `29D55510` (XE1005). Chuẩn hóa `30A-123.4S` thành `30A1234S`.

| Vị trí | Ký tự | Ký tự thay | Biển sinh ra | Có trong sổ? |
|---|---|---|---|---|
| 1 | 3 | không thuộc LOOK_ALIKE | - | - |
| 2 | 0 | D | 3DA1234S | không |
| 3 | A | không thuộc LOOK_ALIKE | - | - |
| 4 | 1 | I | 30AI234S | không |
| 5 | 2 | Z | 30A1Z34S | không |
| 6 | 3 | không thuộc LOOK_ALIKE | - | - |
| 7 | 4 | không thuộc LOOK_ALIKE | - | - |
| 8 | S | 5 | 30A12345 | có (XE1001) |

Kết quả: `["30A12345"]`.

Chạy tay `find_similar("51F-BB8.12")` (chuẩn hóa `51FBB812`):

| Vị trí | Ký tự | Ký tự thay | Biển sinh ra | Có trong sổ? |
|---|---|---|---|---|
| 1 | 5 | S | S1FBB812 | không |
| 2 | 1 | I | 5IFBB812 | không |
| 3 | F | không thuộc LOOK_ALIKE | - | - |
| 4 | B | 8 | 51F8B812 | không |
| 5 | B | 8 | 51FB8812 | không |
| 6 | 8 | B | 51FBBB12 | không |
| 7 | 1 | I | 51FBB8I2 | không |
| 8 | 2 | Z | 51FBB81Z | không |

Kết quả: `[]`. Biển `51F88812` trong sổ khác `51FBB812` ở **hai** vị trí (4 và 5). Mỗi biển sinh ra chỉ thay đúng một ký tự nên biển nào cũng còn một trong hai chỗ sai (`51F8B812` vẫn khác `51F88812` ở vị trí 5, `51FB8812` khác ở vị trí 4), do đó không biển nào trùng với biển trong sổ.

## 3. Thiết kế find_similar, số biển sinh ra

Thay vì so biển đọc được với mọi biển đã ghi, ta làm ngược lại: sinh ra các biển "có thể là biển đúng" rồi tra từng biển trong `dict`. Một biển đã ghi thỏa yêu cầu khi và chỉ khi nó khác biển đọc được đúng một vị trí và cặp ký tự ở vị trí đó thuộc `LOOK_ALIKE`. Mỗi ký tự trong `LOOK_ALIKE` có đúng một ký tự dễ nhầm với nó, nên tại mỗi vị trí chỉ sinh ra **tối đa một** biển: thay ký tự đó bằng ký tự dễ nhầm. Ký tự không thuộc `LOOK_ALIKE` thì không sinh biển nào. Duyệt vị trí từ trái sang phải nên kết quả tự nhiên đúng thứ tự yêu cầu.

Số biển sinh ra: tối đa L, tức **tối đa 8** với biển 8 ký tự (đúng bằng số ký tự của biển thuộc các ký tự `0 D 8 B 1 I 5 S 2 Z`). Ví dụ `30A1234S` sinh 4 biển (vị trí 2, 4, 5, 8), `51FBB812` sinh 7 biển.

Chi phí mỗi lần: dựng mỗi biển mất O(L) (cắt và ghép chuỗi), tra dict mất O(L) cho việc băm chuỗi và O(1) kỳ vọng cho phần còn lại, nên mỗi biển O(L), tổng **O(L²)** cho một lần `find_similar`. Với L ≤ 8 đó là hằng số (cỡ 64 thao tác ký tự) và **không phụ thuộc N**. Bộ nhớ phụ O(L) cho mỗi biển sinh ra (tạo xong, tra xong, bỏ), kết quả trả về có tối đa L biển.

## 4. So với cách duyệt mọi biển

Cách duyệt mọi biển: với mỗi lần tra, đi qua toàn bộ N biển đã ghi, đếm số vị trí khác nhau và kiểm tra cặp khác biệt thuộc `LOOK_ALIKE`. Chi phí O(N·L) mỗi lần.

Với N = 100.000 xe và 50.000 lần tra:

| Cách | Số phép so sánh (ước tính) | Thời gian đo |
|---|---|---|
| Duyệt mọi biển | 50.000 x 100.000 = 5 x 10^9 lần so sánh biển, mỗi lần tới 8 ký tự (tối đa 4 x 10^10 so sánh ký tự) | Đo 20 lần tra mất 0,045 giây mỗi lần, suy ra 50.000 lần khoảng 2.250 giây (khoảng 38 phút), ước lượng |
| Sinh biển rồi tra dict | Tối đa 8 x 50.000 = 400.000 lần tra dict | 50.000 lần `find_similar` mất 0,103 giây |

Cách sinh biển nhanh hơn cỡ 12.500 lần về số lần tra, và trong thực tế chênh lệch thời gian còn lớn hơn (hàng chục nghìn lần). Cách duyệt mọi biển không thể xong trong 3 giây như bẫy 5 yêu cầu.

## 5. Bộ dữ liệu thử

Sổ: `30A12345` (XE1001), `51F88812` (XE1002), `30A12346` (XE1003), `29D55510` (XE1005). Kết quả mong đợi được tính tay trước khi chạy; cột cuối là kết quả chạy thật.

| Bẫy | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| 1 | `find("30a12345")` | `XE1001` | `XE1001` |
| 1 | `find("30A 12345")` | `XE1001` | `XE1001` |
| 1 | `find("30A-123.45")` | `XE1001` | `XE1001` |
| 2 | `add("3OA-111.11", "XE1004")` | `Biển số không hợp lệ: 3OA-111.11` | `Biển số không hợp lệ: 3OA-111.11` |
| 2 | `add("30AB12345", "X")` | `Biển số không hợp lệ: 30AB12345` | `Biển số không hợp lệ: 30AB12345` |
| 2 | `add("", "X")` | `Biển số không hợp lệ: ` | `Biển số không hợp lệ: ` |
| 2 | `add("30A-1234", "XE2000")` (4 số cuối, hợp lệ) | `Đã ghi 30A1234 -> XE2000` | `Đã ghi 30A1234 -> XE2000` |
| 1 | `add("30a12345", "XE1009")` (trùng) | `Biển số đã có: 30A12345 (XE1001)` | `Biển số đã có: 30A12345 (XE1001)` |
| 3 | `find_similar("51F-BB8.12")` | `[]` | `[]` |
| 4 | `find_similar("290-555.10")` | `["29D55510"]` | `["29D55510"]` |
| 4 | `find_similar("30A-123.47")` | `[]` | `[]` |
| 4 | `gate_message("30A-I23.45")` | `Kiểm tra lại: 30AI2345 có thể là 30A12345 (XE1001)` | `Kiểm tra lại: 30AI2345 có thể là 30A12345 (XE1001)` |
| 2, 4 | `gate_message("29O-555.10")` (chữ O không thuộc cặp) | `Không có xe: 29O55510` | `Không có xe: 29O55510` |
| 5 | Ghi 100.000 biển, 50.000 lần `gate_message`, 50.000 lần `find_similar` | Xong trong tối đa 3 giây | 0,32 giây (add 0,180 + gate 0,038 + find_similar 0,103) |

Đã chạy `python tra_bien_so.py` (in đúng 12 dòng của kịch bản) và `pytest -q` (6 test xanh). Máy đo: Python 3.12.3, Linux x86_64 (máy ảo).

## 6. Độ phức tạp

L là độ dài biển (tối đa 8), N là số xe. Vì L nhỏ và cố định nên các hàm đều coi như O(1) theo N; cột "theo L" ghi rõ để thấy nguồn gốc chi phí.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize_plate` (có sẵn) | O(L): các lần `replace` và `upper` duyệt chuỗi | O(L) cho chuỗi mới |
| `is_valid_plate` | O(L): kiểm tra độ dài rồi từng ký tự | O(1) |
| `add` | O(L) kỳ vọng: chuẩn hóa, kiểm tra dạng, tra và ghi dict | O(L) tạm thời; sổ chiếm O(N·L) cho N biển |
| `find` | O(L) kỳ vọng: chuẩn hóa và một lần tra dict | O(L) |
| `find_similar` | O(L²): tối đa L biển sinh ra, mỗi biển O(L); không phụ thuộc N | O(L) cho mỗi biển tạm; kết quả tối đa L biển |
| `gate_message` | O(L²): một lần `find`, nếu không có thì một lần `find_similar` | O(L²) trong trường hợp xấu (chuỗi thông báo chứa tối đa L biển) |

Lý do chung: toàn bộ tốc độ đến từ việc lưu biển đã chuẩn hóa trong `dict` (bảng băm), tra theo khóa là O(1) kỳ vọng nên chi phí không tăng khi sổ lớn. Cách duyệt mọi biển nếu dùng sẽ là O(N·L) cho `find_similar`.

## Nghiên cứu mở rộng

Nội dung tìm hiểu (bằng lời của bạn):

Trong bảng băm địa chỉ mở, mọi khóa nằm ngay trong mảng chính, không có list nối thêm. Khi hai khóa băm vào cùng một ô, khóa đến sau phải tìm ô khác; với dò tuyến tính thì thử lần lượt ô kế tiếp, kế tiếp nữa (vòng lại đầu mảng) cho tới khi gặp ô trống. Tra cứu cũng đi đúng đường đó: bắt đầu từ ô băm, đi tiếp cho tới khi thấy khóa (thành công) hoặc gặp ô trống (không có). Vì thế bảng càng đầy thì đường đi càng dài.

Điểm yếu đặc trưng là **gom cụm sơ cấp** (primary clustering): một khóa mới rơi vào bất kỳ ô nào của một cụm đang có đều bị đẩy tới cuối cụm và làm cụm dài thêm, nên cụm càng dài càng dễ lớn tiếp. Chaining thì không bị: va chạm chỉ làm list của đúng ô đó dài ra, không ảnh hưởng ô khác, và hệ số tải có thể lớn hơn 1. Công thức kỳ vọng trong tài liệu: tra thấy khoảng (1 + 1/(1 - α)) / 2 lần dò, tra không thấy khoảng (1 + 1/(1 - α)²) / 2 lần dò; chaining tra thấy khoảng 1 + α/2 lần so sánh.

Cách làm: `nghien_cuu.py` tạo bảng 10.007 ô, đưa vào 0,5 / 0,75 / 0,9 / 0,99 x 10.007 biển số ngẫu nhiên không trùng (dạng 2 số, 1 chữ, 5 số), vào cả bảng địa chỉ mở dò tuyến tính và bảng chaining với cùng hàm băm đa thức, rồi tra lại mọi khóa và đếm trung bình. Mỗi mức tải lấy trung bình của 5 bộ biển ngẫu nhiên để giảm nhiễu. "Lần dò" là số ô đã xem tính cả ô cuối; "so sánh" ở chaining là vị trí của khóa trong list (đếm từ 1).

| Thử | Kết quả | Ghi chú |
|---|---|---|
| Hệ số tải 0,5 | Địa chỉ mở 1,471 lần dò; chaining 1,247 so sánh | Lý thuyết 1,500 và 1,250. Tra khóa không có: 2,47 lần dò so với 0,5 so sánh. Gần như ngang nhau |
| Hệ số tải 0,75 | Địa chỉ mở 2,427 lần dò; chaining 1,369 so sánh | Lý thuyết 2,500 và 1,375. Tra khóa không có: 7,93 lần dò so với 0,75 |
| Hệ số tải 0,9 | Địa chỉ mở 5,047 lần dò; chaining 1,444 so sánh | Lý thuyết 5,500 và 1,450. Tra khóa không có: 41,37 lần dò so với 0,90. Dò tuyến tính đã tệ rõ |
| Hệ số tải 0,99 | Địa chỉ mở 30,200 lần dò; chaining 1,489 so sánh | Lý thuyết 50,5 và 1,495 (công thức dành cho bảng rất lớn, bảng 10.007 ô nhỏ hơn nên đo thấp hơn). Tra khóa không có: 1.598,5 lần dò (gần như quét hết cụm) so với 0,99 |

Phiên bản Python và máy đo: Python 3.12.3, Linux x86_64 (máy ảo). Số đo gần với lý thuyết ở mọi mức tải (chaining sát tới 3 chữ số thập phân); có thể khác chút ít khi chạy lại trên máy khác vì bộ biển ngẫu nhiên, nhưng xu hướng giữ nguyên.

Kết luận gửi nhóm: bảng địa chỉ mở dò tuyến tính phải giữ hệ số tải thấp vì mọi khóa chen trong cùng một mảng và gom cụm sơ cấp khiến số lần dò tăng nhanh theo dạng 1/(1 - α) khi tra thấy và 1/(1 - α)² khi tra không thấy, còn chaining chỉ tăng chậm theo dạng 1 + α/2. Dò tuyến tính bắt đầu tệ rõ rệt từ khoảng α = 0,75 đến 0,9: ở 0,9 tra thấy mất trung bình hơn 5 lần dò (gấp 3,5 lần chaining) và tra không thấy mất tới 41 lần dò, ở 0,99 tra thấy đã mất 30 lần dò, còn tra không thấy gần như phải quét cả cụm. Nếu dùng dò tuyến tính cho bãi xe (nơi nhiều lần tra không thấy như biển đọc nhầm), nên giữ α không quá khoảng 0,5 đến 0,7 và mở rộng bảng khi vượt ngưỡng; còn với chaining có thể để α cao hơn mà vẫn nhanh. Điều này cũng giải thích vì sao bài này dùng `dict` của Python (đã tự quản lý hệ số tải và mở rộng bảng).

Nguồn đã đọc:

1. Harvey Mudd College, CS 70, bài "Linear Probing" (primary clustering và công thức số lần dò kỳ vọng): https://www.cs.hmc.edu/cs70/lessons/week12/lesson2/linearprobing/
2. Wikipedia, "Open addressing" (hệ số tải điển hình với địa chỉ mở và chaining): https://en.wikipedia.org/wiki/Open_addressing
3. Wikipedia, "Linear probing" (phân tích, độ phức tạp theo hệ số tải): https://en.wikipedia.org/wiki/Linear_probing
