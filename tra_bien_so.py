"""Tra xe theo biển số đọc từ camera cổng bãi xe Xanh SM, kể cả khi camera đọc nhầm một ký tự."""

LOOK_ALIKE = {"0": "D", "D": "0", "8": "B", "B": "8", "1": "I", "I": "1", "5": "S", "S": "5", "2": "Z", "Z": "2"}

CHU_SO = "0123456789"
CHU_CAI = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def normalize_plate(raw):
    """Có sẵn. Bỏ dấu gạch, dấu chấm, khoảng trắng; chữ in hoa. Ví dụ "30A-123.45" thành "30A12345"."""
    return raw.replace("-", "").replace(".", "").replace(" ", "").upper()


def is_valid_plate(plate):
    """Biển (đã chuẩn hóa) hợp lệ: 2 chữ số, 1 chữ cái, rồi 4 hoặc 5 chữ số."""
    # Độ phức tạp: O(L) với L là độ dài biển (L <= 8 nên coi là O(1)); bộ nhớ phụ O(1).
    # Dùng bảng ký tự tường minh (không dùng isdigit/isalpha) để chữ số/chữ cái Unicode lạ không lọt qua.
    if len(plate) not in (7, 8):
        return False
    if plate[0] not in CHU_SO or plate[1] not in CHU_SO or plate[2] not in CHU_CAI:
        return False
    return all(ky_tu in CHU_SO for ky_tu in plate[3:])


class PlateIndex:
    def __init__(self):
        # dict: biển đã chuẩn hóa -> mã xe. Tra theo khóa là O(1) trung bình, nền tảng của cả find_similar.
        self.vehicles = {}

    def add(self, raw, vehicle):
        """Ghi biển số của một xe; trả dòng thông báo."""
        # Thời gian O(L), bộ nhớ phụ O(L) cho chuỗi chuẩn hóa.
        plate = normalize_plate(raw)
        if not is_valid_plate(plate):
            return "Biển số không hợp lệ: %s" % raw
        if plate in self.vehicles:
            return "Biển số đã có: %s (%s)" % (plate, self.vehicles[plate])
        self.vehicles[plate] = vehicle
        return "Đã ghi %s -> %s" % (plate, vehicle)

    def find(self, raw):
        """Mã xe của biển số đọc được, không có thì None."""
        # Không kiểm tra dạng: biển sai dạng đơn giản là không có trong dict. O(L) thời gian, O(L) bộ nhớ phụ.
        return self.vehicles.get(normalize_plate(raw))

    def find_similar(self, raw):
        """Các biển đã ghi khác biển đọc được đúng một ký tự theo bảng LOOK_ALIKE, theo thứ tự vị trí ký tự."""
        # Thay vì so với mọi biển đã ghi (O(N * L)), ta sinh các biển "có thể đúng": tại mỗi vị trí có ký tự
        # thuộc LOOK_ALIKE, đổi nó sang ký tự dễ nhầm duy nhất của nó, rồi tra dict.
        # Tối đa L biển sinh ra (L <= 8), mỗi biển O(L) để dựng và băm => O(L^2) mỗi lần, không phụ thuộc N.
        # Bộ nhớ phụ: O(L) cho mỗi biển sinh ra (tạo xong tra xong, không giữ lại).
        plate = normalize_plate(raw)
        ket_qua = []
        for vi_tri, ky_tu in enumerate(plate):  # duyệt từ trái sang phải => đúng thứ tự yêu cầu
            thay = LOOK_ALIKE.get(ky_tu)
            if thay is None:
                continue  # ký tự này không thuộc cặp dễ nhầm, bỏ qua (bẫy 4)
            bien_sinh_ra = plate[:vi_tri] + thay + plate[vi_tri + 1:]
            if bien_sinh_ra in self.vehicles:
                ket_qua.append(bien_sinh_ra)
        return ket_qua

    def gate_message(self, raw):
        """Dòng hiển thị ở cổng bãi xe."""
        plate = normalize_plate(raw)
        vehicle = self.vehicles.get(plate)
        if vehicle is not None:
            return "Mở cổng: %s (%s)" % (plate, vehicle)
        goi_y = self.find_similar(plate)
        if goi_y:
            chuoi = ", ".join("%s (%s)" % (bien, self.vehicles[bien]) for bien in goi_y)
            return "Kiểm tra lại: %s có thể là %s" % (plate, chuoi)
        return "Không có xe: %s" % plate


if __name__ == "__main__":
    index = PlateIndex()
    for raw, vehicle in [("30A-123.45", "XE1001"), ("51F-888.12", "XE1002"), ("30A 12346", "XE1003"),
                         ("30a12345", "XE1009"), ("3OA-111.11", "XE1004"), ("29D-555.10", "XE1005")]:
        print(index.add(raw, vehicle))
    for raw in ("30A12345", "51F-BB8.12", "30A-I23.45", "290-555.10", "30A-123.4S", "30A-123.47"):
        print(index.gate_message(raw))
