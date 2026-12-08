# Pipeline tamamlanana kadar kullanılan örnek veri.
from src.core.modeller import (
    AramaSonucu, BudamaIstatistigi, IstenenTetkik, KaynakKarari,
    TaniSonucu, TriyajSonucu, YolculukBacagi,
)


def ornek_triyaj():
    return TriyajSonucu(aciliyet=69.9, renk="SARI")


def ornek_tani_gecmisi():
    ilk_tur = TaniSonucu(
        durum="TETKIK_GEREKLI",
        on_tanilar=["akut_mi_suphesi"],
        son_renk="SARI",
        istenen_tetkikler=[IstenenTetkik("troponin", "LABORATUVAR", "akut_mi_suphesi'ni doğrulamak için")],
    )
    ikinci_tur = TaniSonucu(
        durum="KESIN",
        on_tanilar=["akut_mi_suphesi"],
        hedef_unite="ANJIYO",
        gereken_kaynak=["YBU_YATAGI"],
        son_renk="KIRMIZI",
    )
    return [ilk_tur, ikinci_tur]


def ornek_kaynak_karari():
    istatistik = BudamaIstatistigi(3203, 555, 2648, 82.67, 6)
    return KaynakKarari(en_iyi_hamle="YBU_YATAGI -> yeni hasta", istatistik=istatistik)


def ornek_arama(yol, maliyet, genisletilen):
    return AramaSonucu(algoritma="UCS", bulundu=True, yol=yol, maliyet=maliyet,
                       genisletilen_dugum_sayisi=genisletilen, sure_ms=0.5, sezgisel=None)


def ornek_yolculuk():
    giris_acil = ornek_arama(["AMBULANS_RAMPASI", "ACIL"], 8.0, 2)
    acil_lab = ornek_arama(
        ["ACIL", "ASN_A_K0", "K0_03", "K0_04", "POLIKLINIK", "ASN_B_K0", "ASN_B_K1", "LABORATUVAR"],
        175.0, 35)
    lab_anjiyo = ornek_arama(
        ["LABORATUVAR", "ASN_B_K1", "ASN_B_K2", "AMELIYATHANE", "K2_03", "KOPRU", "K2_02", "ASN_A_K2", "ANJIYO"],
        180.0, 22)
    return [
        YolculukBacagi("AMBULANS_RAMPASI", "ACIL", "triyaj ve ilk çıkarım", giris_acil, 0),
        YolculukBacagi("ACIL", "LABORATUVAR", "troponin tetkiki", acil_lab, 900),
        YolculukBacagi("LABORATUVAR", "ANJIYO", "tedavi", lab_anjiyo, 0),
    ]


ORNEKLER = {
    "triyaj": ornek_triyaj,
    "tani_gecmisi": ornek_tani_gecmisi,
    "kaynak_karari": ornek_kaynak_karari,
    "yolculuk": ornek_yolculuk,
}


def eksikleri_doldur(sonuc):
    # Gerçek pipeline triyajı her zaman doldurur; o zaman boş alan gerçekten boştur (ör. kaynak gerekmedi).
    if sonuc.triyaj is not None:
        return []
    doldurulan = []
    for alan, uretici in ORNEKLER.items():
        if not getattr(sonuc, alan):
            setattr(sonuc, alan, uretici())
            doldurulan.append(alan)
    return doldurulan
