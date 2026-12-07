import math

from src.adversarial import alfabeta as ab
from src.adversarial import minimax as mm
from src.adversarial.degerlendirme import statik_degerlendirme
from src.adversarial.oyun import PAS, baslangic_durumu, fayda, uygula
from src.core.modeller import AcilVaka, KaynakDurumu, PlanliOperasyon


def ornek_kaynak_durumu():
    a1 = AcilVaka(1, 80.0, ["AMELIYATHANE", "CERRAHI_EKIP"])
    a2 = AcilVaka(2, 60.0, ["YBU_YATAGI"])
    p1 = PlanliOperasyon("P1", 70.0, ["AMELIYATHANE", "CERRAHI_EKIP"])
    p2 = PlanliOperasyon("P2", 50.0, ["YBU_YATAGI"])
    return KaynakDurumu(1, 1, 1, [a1, a2], [p1, p2])


def buyuk_kaynak_durumu():
    acil = [
        AcilVaka(1, 85.0, ["AMELIYATHANE", "CERRAHI_EKIP"]),
        AcilVaka(2, 70.0, ["YBU_YATAGI"]),
        AcilVaka(3, 60.0, ["YBU_YATAGI", "CERRAHI_EKIP"]),
        AcilVaka(4, 45.0, ["AMELIYATHANE"]),
    ]
    planli = [
        PlanliOperasyon("P1", 75.0, ["AMELIYATHANE", "CERRAHI_EKIP"]),
        PlanliOperasyon("P2", 55.0, ["YBU_YATAGI"]),
        PlanliOperasyon("P3", 40.0, ["AMELIYATHANE"]),
    ]
    return KaynakDurumu(2, 2, 2, acil, planli)


def ornek_durum():
    return baslangic_durumu(ornek_kaynak_durumu())


def agac_kur(monkeypatch, yapraklar):
    def agac_hamleleri(dugum):
        return list(range(len(dugum)))

    def agac_uygula(dugum, hamle):
        return dugum[hamle]

    def yaprak_mi(dugum):
        return not isinstance(dugum, list)

    def yaprak_degeri(dugum):
        yapraklar.append(dugum)
        return dugum

    monkeypatch.setattr(ab, "hamleler", agac_hamleleri)
    monkeypatch.setattr(ab, "uygula", agac_uygula)
    monkeypatch.setattr(ab, "bitti_mi", yaprak_mi)
    monkeypatch.setattr(ab, "fayda", yaprak_degeri)
    return yaprak_degeri


def agaci_coz(monkeypatch, agac):
    yapraklar = []
    yaprak_degeri = agac_kur(monkeypatch, yapraklar)
    sayac = {"dugum": 0, "budanan": 0}
    deger = ab.alfabeta(agac, 10, -math.inf, math.inf, True, yaprak_degeri, sayac)
    return deger, yapraklar, sayac


def test_genel_agac_budama(monkeypatch):
    deger, yapraklar, sayac = agaci_coz(monkeypatch, [[3, 12, 8], [2, 4, 6], [14, 5, 2]])
    assert deger == 3
    assert yapraklar == [3, 12, 8, 2, 14, 5, 2]
    assert sayac["budanan"] == 2
    assert sayac["dugum"] == 11


def test_uc_seviyeli_agac_a_b_c_d_e(monkeypatch):
    deger, yapraklar, sayac = agaci_coz(monkeypatch, [[[2, 3], [5, 9]], [[0], [7, 4]], [[2, 1], [5, 6]]])
    assert deger == 3
    assert yapraklar == [2, 3, 5, 0, 2, 1]
    assert sayac["budanan"] == 3
    assert sayac["dugum"] == 14


MUKEMMEL_SIRALI_AGAC = [
    [[21, 20, 19], [24, 23, 22], [27, 26, 25]],
    [[12, 11, 10], [15, 14, 13], [18, 17, 16]],
    [[3, 2, 1], [6, 5, 4], [9, 8, 7]],
]


def ters_cevir(dugum):
    if not isinstance(dugum, list):
        return dugum
    sonuc = []
    for cocuk in reversed(dugum):
        sonuc.append(ters_cevir(cocuk))
    return sonuc


def test_mukemmel_sirali_agac(monkeypatch):
    deger, yapraklar, sayac = agaci_coz(monkeypatch, MUKEMMEL_SIRALI_AGAC)
    assert deger == 21
    assert yapraklar == [21, 20, 19, 24, 27, 12, 11, 10, 3, 2, 1]
    assert sayac["budanan"] == 8


def test_kotu_siralama_daha_az_budar(monkeypatch):
    deger, yapraklar, sayac = agaci_coz(monkeypatch, ters_cevir(MUKEMMEL_SIRALI_AGAC))
    assert deger == 21
    assert len(yapraklar) == 27
    assert sayac["budanan"] == 0


def test_max_dugumunde_beta_budamasi(monkeypatch):
    deger, yapraklar, sayac = agaci_coz(monkeypatch, [[[5, 6], [7, 4, 5]], [[3]]])
    assert deger == 6
    assert yapraklar == [5, 6, 7, 3]
    assert sayac["budanan"] == 2


def test_alpha_beta_guncellenmesi(monkeypatch):
    agac_kur(monkeypatch, [])
    asil_alfabeta = ab.alfabeta
    girisler = []

    def izleyici(dugum, derinlik, alpha, beta, max_mi, degerlendir, sayac, sirali=False):
        girisler.append((dugum, alpha, beta))
        return asil_alfabeta(dugum, derinlik, alpha, beta, max_mi, degerlendir, sayac, sirali)

    monkeypatch.setattr(ab, "alfabeta", izleyici)
    sayac = {"dugum": 0, "budanan": 0}
    ab.alfabeta([[3, 12, 8], [2, 4, 6], [14, 5, 2]], 10, -math.inf, math.inf, True, lambda d: d, sayac)

    assert girisler[0] == ([[3, 12, 8], [2, 4, 6], [14, 5, 2]], -math.inf, math.inf)
    assert girisler[1] == ([3, 12, 8], -math.inf, math.inf)
    assert girisler[2] == (3, -math.inf, math.inf)
    assert girisler[3] == (12, -math.inf, 3)
    assert girisler[5] == ([2, 4, 6], 3, math.inf)
    assert girisler[7] == ([14, 5, 2], 3, math.inf)
    assert girisler[9] == (5, 3, 14)


def test_statik_degerlendirme_baslangic():
    assert statik_degerlendirme(ornek_durum()) == 20.0


def test_statik_degerlendirme_hamleden_sonra():
    durum = uygula(ornek_durum(), ornek_durum().bekleyen_acil[0])
    assert statik_degerlendirme(durum) == 90.0


def test_kaynak_oyunu_max_karari():
    hamle, deger, dugum, budanan = ab.en_iyi_hamle_alfabeta(ornek_durum(), 4, fayda)
    assert hamle.id == 1
    assert deger == 30.0
    assert dugum < 23


def test_kaynak_oyunu_min_karari():
    durum = uygula(ornek_durum(), PAS)
    hamle, deger, dugum, budanan = ab.en_iyi_hamle_alfabeta(durum, 4, fayda)
    assert hamle.id == "P1"
    assert deger == -10.0


def test_oyun_bittiyse_hamle_yoktur():
    durum = uygula(uygula(ornek_durum(), PAS), PAS)
    assert ab.en_iyi_hamle_alfabeta(durum, 4, fayda) == (None, 0.0, 1, 0)


def test_minimax_ile_ayni_sonuc_her_derinlikte():
    for kaynak in [ornek_kaynak_durumu(), buyuk_kaynak_durumu()]:
        durum = baslangic_durumu(kaynak)
        for derinlik in range(1, 7):
            mm_hamle, mm_deger, mm_dugum = mm.en_iyi_hamle_minimax(durum, derinlik, statik_degerlendirme)
            ab_hamle, ab_deger, ab_dugum, budanan = ab.en_iyi_hamle_alfabeta(
                durum, derinlik, statik_degerlendirme)
            assert ab_hamle == mm_hamle
            assert ab_deger == mm_deger
            assert ab_dugum <= mm_dugum


def test_sirali_hamleler_ayni_degeri_verir():
    durum = baslangic_durumu(buyuk_kaynak_durumu())
    sirasiz = ab.en_iyi_hamle_alfabeta(durum, 5, statik_degerlendirme)
    sirali = ab.en_iyi_hamle_alfabeta(durum, 5, statik_degerlendirme, sirali=True)
    assert sirali[1] == sirasiz[1]


def esit_degerli_hamleler_kaynak_durumu():
    acil = [
        AcilVaka(1, 57.0, ["AMELIYATHANE", "CERRAHI_EKIP"]),
        AcilVaka(2, 64.0, ["YBU_YATAGI"]),
        AcilVaka(3, 71.0, ["AMELIYATHANE", "CERRAHI_EKIP"]),
        AcilVaka(4, 78.0, ["YBU_YATAGI"]),
    ]
    planli = [
        PlanliOperasyon("P1", 45.0, ["AMELIYATHANE", "CERRAHI_EKIP"]),
        PlanliOperasyon("P2", 50.0, ["YBU_YATAGI"]),
        PlanliOperasyon("P3", 55.0, ["AMELIYATHANE", "CERRAHI_EKIP"]),
        PlanliOperasyon("P4", 60.0, ["YBU_YATAGI"]),
    ]
    return KaynakDurumu(3, 2, 2, acil, planli)


def test_esit_degerli_farkli_hamle_ayni_karardir():
    durum = baslangic_durumu(esit_degerli_hamleler_kaynak_durumu())
    mm_hamle, mm_deger, mm_dugum = mm.en_iyi_hamle_minimax(durum, 4, statik_degerlendirme)
    ab_hamle, ab_deger, ab_dugum, budanan = ab.en_iyi_hamle_alfabeta(durum, 4, statik_degerlendirme, sirali=True)
    assert mm_hamle.id == 2
    assert ab_hamle.id == 3
    assert mm_deger == ab_deger == 48.0

    sonuc = ab.budama_analizi(esit_degerli_hamleler_kaynak_durumu(), 4, sirali=True)
    assert sonuc["ayni_karar_mi"] is True


def test_budama_analizi():
    sonuc = ab.budama_analizi(buyuk_kaynak_durumu(), 5)
    assert sonuc["ayni_karar_mi"] is True
    assert sonuc["alfabeta_dugum_sayisi"] < sonuc["minimax_dugum_sayisi"]
    assert sonuc["budanan_dugum_sayisi"] == sonuc["minimax_dugum_sayisi"] - sonuc["alfabeta_dugum_sayisi"]
    assert 0 < sonuc["tasarruf_yuzdesi"] < 100
