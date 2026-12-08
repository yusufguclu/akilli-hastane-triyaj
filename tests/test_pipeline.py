import copy

from src.core.modeller import (
    KIRMIZI_ESIGI, SARI_ESIGI, AramaSonucu, IstenenTetkik, SenaryoSonucu, TaniSonucu, TriyajSonucu,
    YolculukBacagi,
)
from src.pipeline import (
    DERINLIK_SINIRI, MAX_TETKIK_TURU, hasta_yolculugu, kaynak_durumu_olustur, oyun_aciliyeti,
    siradaki_tetkikler, son_hedef, tani_dogru_mu, tetkikleri_ac, toplam_sure_hesapla, triyaj_yeri,
)
from src.senaryo import KAYNAK_IHTIYACLARI, TANI_PROFILLERI, hastane_durumu_uret, senaryo_uret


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


def yolculuk(tani, tohum=0, kapali_kenarlar=None):
    hasta, gizli, gercek = senaryo_uret(tohum, tani)
    return hasta_yolculugu(hasta, gizli, gercek, hastane_durumu_uret(tohum), kapali_kenarlar)


def test_hasta_yolculugu_senaryo_sonucu_dondurur():
    hasta, gizli, gercek = senaryo_uret(tohum=7)
    sonuc = hasta_yolculugu(hasta, gizli, gercek, hastane_durumu_uret(tohum=7),
                            kapali_kenarlar=[("ASN_A_K1", "ASN_A_K2")])
    assert isinstance(sonuc, SenaryoSonucu)
    assert sonuc.hasta is hasta
    assert sonuc.gercek_tani == gercek
    assert sonuc.kapali_kenarlar == [("ASN_A_K1", "ASN_A_K2")]


def test_yolculuk_giristen_acile_baslar_ve_hedefte_biter():
    sonuc = yolculuk("akut_mi_suphesi")
    ilk, son = sonuc.yolculuk[0], sonuc.yolculuk[-1]
    assert ilk.nereden == sonuc.hasta.giris_noktasi and ilk.nereye == "ACIL"
    assert son.nereye == sonuc.tani_gecmisi[-1].hedef_unite == "ANJIYO"
    for bacak in sonuc.yolculuk:
        assert bacak.arama.algoritma == "ASTAR" and bacak.arama.sezgisel == "SLD"
        assert bacak.arama.yol[0] == bacak.nereden and bacak.arama.yol[-1] == bacak.nereye


def test_triyaj_yeri_girise_gore_secilir():
    assert triyaj_yeri("ANA_GIRIS") == "ANA_GIRIS"
    assert triyaj_yeri("AMBULANS_RAMPASI") == "ACIL"
    assert triyaj_yeri("HELIPAD") == "ACIL"


def test_ana_giriste_yesil_hasta_acile_ugramadan_poliklinige_gider():
    sonuc = yolculuk("ust_solunum_yolu_enfeksiyonu")
    assert sonuc.hasta.giris_noktasi == "ANA_GIRIS"
    assert [(b.nereden, b.nereye) for b in sonuc.yolculuk] == [("ANA_GIRIS", "ANA_GIRIS"),
                                                                ("ANA_GIRIS", "POLIKLINIK")]
    assert sonuc.yolculuk[0].arama.maliyet == 0
    assert all("ACIL" not in b.arama.yol for b in sonuc.yolculuk)


def test_ana_giriste_sari_hasta_acile_sevk_edilir():
    sonuc = yolculuk("apandisit_suphesi")
    assert sonuc.tani_gecmisi[0].son_renk == "SARI"
    assert [b.nereye for b in sonuc.yolculuk] == ["ANA_GIRIS", "ACIL", "LABORATUVAR", "AMELIYATHANE"]
    assert sonuc.yolculuk[1].amac == "acil servise sevk"


def test_tetkik_turu_gizli_sonucu_acar_ve_yeniden_cikarim_yapar():
    sonuc = yolculuk("akut_mi_suphesi")
    assert [t.durum for t in sonuc.tani_gecmisi] == ["TETKIK_GEREKLI", "KESIN"]
    tetkik_bacagi = sonuc.yolculuk[1]
    assert tetkik_bacagi.nereye == "LABORATUVAR"
    assert tetkik_bacagi.bekleme_sn > 0
    assert sonuc.hasta.tetkikler.troponin is not None


def test_hayati_tehditte_tetkik_beklenmez():
    sonuc = yolculuk("hemorajik_sok_suphesi")
    assert len(sonuc.tani_gecmisi) == 1
    assert [b.nereye for b in sonuc.yolculuk] == ["ACIL", "AMELIYATHANE"]


def test_formdan_gelen_hasta_tetkige_gonderilmez():
    hasta, _, _ = senaryo_uret(0, "akut_mi_suphesi")
    sonuc = hasta_yolculugu(hasta)
    assert len(sonuc.tani_gecmisi) == 1
    assert sonuc.tani_dogru_mu is None
    assert [b.bekleme_sn for b in sonuc.yolculuk] == [0, 0]


def test_kaynak_gerekiyorsa_oyun_oynanir():
    sonuc = yolculuk("sepsis_suphesi")
    karar = sonuc.kaynak_karari
    assert karar.istatistik.derinlik_siniri == DERINLIK_SINIRI
    assert karar.istatistik.alfabeta_dugum_sayisi <= karar.istatistik.minimax_dugum_sayisi
    assert karar.atamalar[sonuc.hasta.id] == ["YBU_YATAGI"]


def test_kaynak_gerekmiyorsa_oyun_oynanmaz():
    assert yolculuk("basit_enfeksiyon").kaynak_karari is None


def test_tani_yoksa_yesil_poliklinige_digerleri_acile():
    assert son_hedef(TaniSonucu(durum="KESIN", son_renk="YESIL")) == "POLIKLINIK"
    assert son_hedef(TaniSonucu(durum="KESIN", son_renk="SARI")) == "ACIL"
    assert son_hedef(TaniSonucu(durum="KESIN", son_renk="KIRMIZI")) == "ACIL"
    assert son_hedef(TaniSonucu(durum="KESIN", hedef_unite="YBU", son_renk="YESIL")) == "YBU"


def test_kapali_kenar_rotada_kullanilmaz():
    son = yolculuk("akut_mi_suphesi").yolculuk[-1].arama.yol
    a, b = son[1], son[2]
    yeni = yolculuk("akut_mi_suphesi", kapali_kenarlar=[(a, b)]).yolculuk[-1].arama
    assert yeni.bulundu
    kenarlar = set(zip(yeni.yol, yeni.yol[1:]))
    assert (a, b) not in kenarlar and (b, a) not in kenarlar


def test_toplam_sure_yol_ve_beklemelerin_toplami():
    sonuc = yolculuk("akut_mi_suphesi")
    beklenen = sum(b.arama.maliyet + b.bekleme_sn for b in sonuc.yolculuk)
    assert sonuc.toplam_sure_sn == round(beklenen)


def test_tum_tanilarda_yolculuk_tamamlanir():
    for tani in TANI_PROFILLERI:
        for tohum in range(3):
            sonuc = yolculuk(tani, tohum)
            assert 1 <= len(sonuc.tani_gecmisi) <= MAX_TETKIK_TURU + 1
            assert sonuc.triyaj is not None
            assert sonuc.tani_dogru_mu is not None
