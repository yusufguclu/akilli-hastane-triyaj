from src.adversarial.oyun import OyunDurumu, kaynak_yeterli_mi


def kalan_potansiyel(bos_kaynaklar: dict, bekleyenler: list, deger_alani: str) -> float:
    """Kalan kaynaklarla hala atanabilecek vakalarin toplam degeri (en degerliden baslayarak)."""
    kaynaklar = dict(bos_kaynaklar)
    siralilar = sorted(bekleyenler, key=lambda vaka: getattr(vaka, deger_alani), reverse=True)

    toplam = 0.0
    for vaka in siralilar:
        if kaynak_yeterli_mi(kaynaklar, vaka.gereken_kaynak):
            for kaynak in vaka.gereken_kaynak:
                kaynaklar[kaynak] -= 1
            toplam += getattr(vaka, deger_alani)
    return toplam


def statik_degerlendirme(durum: OyunDurumu) -> float:
    """e(p) = (MAX puani - MIN puani) + MAX'in kalan potansiyeli - MIN'in kalan potansiyeli."""
    simdiki = durum.max_puan - durum.min_puan
    max_potansiyel = kalan_potansiyel(durum.bos_kaynaklar, durum.bekleyen_acil, "aciliyet")
    min_potansiyel = kalan_potansiyel(durum.bos_kaynaklar, durum.bekleyen_planli, "oncelik")
    return simdiki + max_potansiyel - min_potansiyel
