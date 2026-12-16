"""Sinh số liệu cho PHAN_TICH.md: bảng chạy tay, bộ dữ liệu thử, đo thời gian 100.000 biển, so với duyệt mọi biển."""
import sys
import time

from tra_bien_so import LOOK_ALIKE, PlateIndex, normalize_plate


def tao_so():
    index = PlateIndex()
    for raw, vehicle in [("30A-123.45", "XE1001"), ("51F-888.12", "XE1002"), ("30A 12346", "XE1003"),
                         ("29D-555.10", "XE1005")]:
        index.add(raw, vehicle)
    return index


def chay_tay(index, raw):
    plate = normalize_plate(raw)
    print("find_similar(%r) -> chuẩn hóa %s" % (raw, plate))
    print("| Vị trí | Ký tự | Ký tự thay | Biển sinh ra | Có trong sổ? |")
    for i, c in enumerate(plate, start=1):
        if c in LOOK_ALIKE:
            b = plate[:i - 1] + LOOK_ALIKE[c] + plate[i:]
            print("| %d | %s | %s | %s | %s |" % (i, c, LOOK_ALIKE[c], b, ("có (%s)" % index.vehicles[b]) if b in index.vehicles else "không"))
        else:
            print("| %d | %s | (không thuộc LOOK_ALIKE) | - | - |" % (i, c))
    print("=>", index.find_similar(raw))


def duyet_moi_bien(vehicles, raw):
    """Cách chậm để so sánh: duyệt mọi biển đã ghi, đếm số vị trí khác nhau."""
    plate = normalize_plate(raw)
    ket_qua = []
    for bien in vehicles:
        if len(bien) != len(plate):
            continue
        khac = [i for i in range(len(plate)) if bien[i] != plate[i]]
        if len(khac) == 1 and LOOK_ALIKE.get(plate[khac[0]]) == bien[khac[0]]:
            ket_qua.append((khac[0], bien))
    return [b for _, b in sorted(ket_qua)]


if __name__ == "__main__":
    index = tao_so()
    chay_tay(index, "30A-123.4S")
    chay_tay(index, "51F-BB8.12")
    # đo thời gian 100.000 biển
    idx = PlateIndex()
    t0 = time.perf_counter()
    for i in range(100000):
        idx.add("%02dA%05d" % (i % 90 + 10, i), "XE%06d" % i)
    t1 = time.perf_counter()
    for i in range(0, 100000, 2):
        idx.gate_message("%02dA%05d" % (i % 90 + 10, i))
    t2 = time.perf_counter()
    for i in range(1, 100000, 2):
        idx.find_similar("%02dA%05d" % (i % 90 + 10, i))
    t3 = time.perf_counter()
    print("add 100000: %.3fs | gate_message 50000: %.3fs | find_similar 50000: %.3fs | tổng %.3fs" % (t1 - t0, t2 - t1, t3 - t2, t3 - t0))
    # đo duyệt mọi biển: 20 lần tra rồi nhân 2.500 để ước lượng 50.000 lần
    t4 = time.perf_counter()
    for i in range(1, 41, 2):
        assert duyet_moi_bien(idx.vehicles, "%02dA%05d" % (i % 90 + 10, i)) == idx.find_similar("%02dA%05d" % (i % 90 + 10, i))
    t5 = time.perf_counter()
    moi = (t5 - t4) / 20
    print("duyệt mọi biển: %.4fs/lần tra => ước lượng 50000 lần: %.0fs (~%.0f phút)" % (moi, moi * 50000, moi * 50000 / 60))
    print("Python", sys.version.split()[0])
