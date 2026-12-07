import copy

from src.core.modeller import (
    KIRMIZI_ESIGI, SARI_ESIGI, AramaSonucu, IstenenTetkik, SenaryoSonucu, TaniSonucu, TriyajSonucu,
    YolculukBacagi,
)
from src.pipeline import (
    hasta_yolculugu, kaynak_durumu_olustur, oyun_aciliyeti, siradaki_tetkikler, tani_dogru_mu,
    tetkikleri_ac, toplam_sure_hesapla,
)
from src.senaryo import KAYNAK_IHTIYACLARI, hastane_durumu_uret, senaryo_uret


def tetkik_isteyen_tani(*tetkikler):
    istenenler = [IstenenTetkik(tetkik=ad, unite="", neden="") for ad in tetkikler]
    return TaniSonucu(durum="TETKIK_GEREKLI", istenen_tetkikler=istenenler)


def test_ayni_unitedeki_eksik_tetkikler_birlikte_secilir():
    hasta, _, _ = senaryo_uret(tohum=1)
    tani = tetkik_isteyen_tani("troponin", "bt_beyin", "d_dimer", "troponin")
    unite, tetkikler = siradaki_tetkikler(tani, hasta)
    assert unite == "LABORATUVAR"
    assert tetkikler == ["troponin", "d_dimer"]


def test_yapilmis_tetkik_tekrar_istenmez():
    hasta, _, _ = senaryo_uret(tohum=1)
    hasta.tetkikler.troponin = 0.01
    unite, tetkikler = siradaki_tetkikler(tetkik_isteyen_tani("troponin", "bt_beyin"), hasta)
    assert unite == "RADYOLOJI"
    assert tetkikler == ["bt_beyin"]
    hasta.tetkikler.bt_beyin = "normal"
    assert siradaki_tetkikler(tetkik_isteyen_tani("troponin", "bt_beyin"), hasta) == (None, [])


def test_tetkik_acma_gizli_degeri_yazar_ve_en_uzun_sureyi_bekler():
    hasta, gizli, _ = senaryo_uret(tohum=5, tani="akut_mi_suphesi")
    gizli_once = copy.deepcopy(gizli)
    bekleme = tetkikleri_ac(hasta, gizli, ["troponin", "laktat"])
    assert hasta.tetkikler.troponin == gizli.troponin
    assert hasta.tetkikler.laktat == gizli.laktat
    assert hasta.tetkikler.ekg is None
    assert bekleme == 900
    assert gizli == gizli_once


def test_gizli_tetkik_yoksa_deger_acilmaz():
    hasta, _, _ = senaryo_uret(tohum=5)
    assert tetkikleri_ac(hasta, None, ["ekg"]) == 120
    assert hasta.tetkikler.ekg is None


def test_oyun_aciliyeti_kural_rengine_yukseltilir_dusurulmez():
    triyaj = TriyajSonucu(aciliyet=55.0, renk="SARI")
    assert oyun_aciliyeti(triyaj, TaniSonucu(durum="KESIN", son_renk="KIRMIZI")) == KIRMIZI_ESIGI
    assert oyun_aciliyeti(triyaj, TaniSonucu(durum="KESIN", son_renk="YESIL")) == 55.0
    dusuk = TriyajSonucu(aciliyet=20.0, renk="YESIL")
    assert oyun_aciliyeti(dusuk, TaniSonucu(durum="KESIN", son_renk="SARI")) == SARI_ESIGI


def test_kaynak_durumu_hastaneyi_degistirmez():
    hastane = hastane_durumu_uret(tohum=3)
    hastane_once = copy.deepcopy(hastane)
    hasta, _, _ = senaryo_uret(tohum=3)
    durum = kaynak_durumu_olustur(hastane, hasta, 80.0, ["YBU_YATAGI"])
    assert durum.acil_vakalar[-1].id == hasta.id
    assert len(durum.acil_vakalar) == len(hastane.acil_vakalar) + 1
    assert hastane == hastane_once


def test_hastane_yuku_gecerli():
    for tohum in range(30):
        hastane = hastane_durumu_uret(tohum=tohum)
        hasta, _, _ = senaryo_uret(tohum=tohum)
        assert hasta.id not in [vaka.id for vaka in hastane.acil_vakalar]
        for vaka in hastane.acil_vakalar + hastane.planli_operasyonlar:
            assert vaka.gereken_kaynak in KAYNAK_IHTIYACLARI
    assert hastane_durumu_uret(tohum=9) == hastane_durumu_uret(tohum=9)


def test_toplam_sure_yol_ve_beklemeyi_toplar():
    yol = AramaSonucu(algoritma="ASTAR", bulundu=True, maliyet=45.6, sure_ms=999.0)
    bulunamayan = AramaSonucu(algoritma="ASTAR", bulundu=False, maliyet=0.0)
    yolculuk = [
        YolculukBacagi("ANA_GIRIS", "ACIL", "triyaj", arama=yol),
        YolculukBacagi("ACIL", "ACIL", "tetkik: ekg", arama=None, bekleme_sn=120),
        YolculukBacagi("ACIL", "YBU", "tedavi", arama=bulunamayan),
    ]
    assert toplam_sure_hesapla(yolculuk) == 166


def test_tani_dogru_mu():
    gecmis = [TaniSonucu(durum="TETKIK_GEREKLI", on_tanilar=["pnomoni_suphesi"]),
              TaniSonucu(durum="KESIN", on_tanilar=["sepsis_suphesi", "pnomoni_suphesi"])]
    assert tani_dogru_mu(gecmis, "sepsis_suphesi") is True
    assert tani_dogru_mu(gecmis, "pnomoni_suphesi") is False
    assert tani_dogru_mu([], "sepsis_suphesi") is False
    assert tani_dogru_mu(gecmis, None) is None


def test_hasta_yolculugu_senaryo_sonucu_dondurur():
    hasta, gizli, gercek = senaryo_uret(tohum=7)
    sonuc = hasta_yolculugu(hasta, gizli, gercek, hastane_durumu_uret(tohum=7),
                            kapali_kenarlar=[("A", "B")])
    assert isinstance(sonuc, SenaryoSonucu)
    assert sonuc.hasta is hasta
    assert sonuc.gercek_tani == gercek
    assert sonuc.kapali_kenarlar == [("A", "B")]


def test_hasta_yolculugu_yalnizca_hasta_ile_cagrilabilir():
    hasta, _, _ = senaryo_uret(tohum=7)
    sonuc = hasta_yolculugu(hasta)
    assert sonuc.gercek_tani is None
    assert sonuc.kapali_kenarlar == []
