"""Nghiên cứu mở rộng: địa chỉ mở dò tuyến tính (linear probing) so với chaining.

Cả hai bảng dùng 10.007 ô, cùng hàm băm, cùng bộ biển số ngẫu nhiên. Với mỗi hệ số tải ta tra lại mọi khóa đã
đưa vào và đếm trung bình:
  - địa chỉ mở: số ô phải xem (lần dò) cho tới khi gặp khóa, tính cả ô cuối;
  - chaining: số lần so sánh khóa trong list của ô, tính cả lần khớp (vị trí khóa trong list, đếm từ 1).
"""
import random
import sys

SO_O = 10007
HE_SO_TAI = (0.5, 0.75, 0.9, 0.99)
SO_LAN_LAP = 5  # lặp lại với 5 bộ biển khác nhau rồi lấy trung bình cho đỡ nhiễu


def ham_bam(khoa):
    """Hàm băm đa thức cố định (hash() của Python đổi theo mỗi lần chạy nên không dùng)."""
    gia_tri = 0
    for ky_tu in khoa:
        gia_tri = (gia_tri * 31 + ord(ky_tu)) % SO_O
    return gia_tri


def tao_bien_so(so_luong, rng):
    """So_luong biển số ngẫu nhiên, không trùng, dạng 2 chữ số + 1 chữ cái + 5 chữ số."""
    tap = set()
    while len(tap) < so_luong:
        tap.add("%02d%s%05d" % (rng.randint(10, 99), chr(rng.randint(65, 90)), rng.randint(0, 99999)))
    return list(tap)


def them_dia_chi_mo(bang, khoa):
    """Đưa khóa vào bảng địa chỉ mở dò tuyến tính: va chạm thì sang ô trống kế tiếp (vòng lại đầu bảng)."""
    o = ham_bam(khoa)
    while bang[o] is not None:
        o = (o + 1) % SO_O
    bang[o] = khoa


def do_tim_dia_chi_mo(bang, khoa):
    """Số lần dò (số ô đã xem) để tìm thấy khóa."""
    o = ham_bam(khoa)
    lan_do = 1
    while bang[o] != khoa:
        o = (o + 1) % SO_O
        lan_do += 1
    return lan_do


def do_khong_thay_dia_chi_mo(bang, khoa):
    """Số lần dò cho tới khi gặp ô trống (tra khóa không có trong bảng)."""
    o = ham_bam(khoa)
    lan_do = 1
    while bang[o] is not None:
        o = (o + 1) % SO_O
        lan_do += 1
    return lan_do


def chay(he_so_tai, seed):
    rng = random.Random(seed)
    so_khoa = int(he_so_tai * SO_O)
    cac_khoa = tao_bien_so(so_khoa, rng)
    # địa chỉ mở
    bang = [None] * SO_O
    for khoa in cac_khoa:
        them_dia_chi_mo(bang, khoa)
    tb_dia_chi_mo = sum(do_tim_dia_chi_mo(bang, k) for k in cac_khoa) / so_khoa
    # chaining
    cac_list = [[] for _ in range(SO_O)]
    for khoa in cac_khoa:
        cac_list[ham_bam(khoa)].append(khoa)
    tong = sum(cac_list[ham_bam(k)].index(k) + 1 for k in cac_khoa)
    tb_chaining = tong / so_khoa
    # tra khóa KHÔNG có trong bảng (phụ, để thấy rõ nhất chỗ dò tuyến tính tệ đi)
    khong_co = [k for k in tao_bien_so(2000, random.Random(seed + 1000)) if k not in set(cac_khoa)][:1000]
    tb_dc_khong_thay = sum(do_khong_thay_dia_chi_mo(bang, k) for k in khong_co) / len(khong_co)
    tb_ch_khong_thay = sum(len(cac_list[ham_bam(k)]) for k in khong_co) / len(khong_co)
    return tb_dia_chi_mo, tb_chaining, tb_dc_khong_thay, tb_ch_khong_thay


if __name__ == "__main__":
    print("Python", sys.version.split()[0], "| bảng", SO_O, "ô | trung bình", SO_LAN_LAP, "bộ biển ngẫu nhiên")
    print("%-8s %-22s %-22s %-24s %-24s" % ("alpha", "dia chi mo (thay)", "chaining (thay)",
                                           "dia chi mo (khong thay)", "chaining (khong thay)"))
    for alpha in HE_SO_TAI:
        ket_qua = [chay(alpha, seed) for seed in range(SO_LAN_LAP)]
        a, b, c, d = (sum(x[i] for x in ket_qua) / SO_LAN_LAP for i in range(4))
        ly_thuyet_dc = 0.5 * (1 + 1 / (1 - alpha))
        ly_thuyet_ch = 1 + alpha / 2
        ly_thuyet_dc_kt = 0.5 * (1 + 1 / (1 - alpha) ** 2)
        print("%-8s %-22s %-22s %-24s %-24s" % (alpha, "%.3f (lt %.3f)" % (a, ly_thuyet_dc),
              "%.3f (lt %.3f)" % (b, ly_thuyet_ch), "%.2f (lt %.2f)" % (c, ly_thuyet_dc_kt), "%.3f (lt %.3f)" % (d, alpha)))
