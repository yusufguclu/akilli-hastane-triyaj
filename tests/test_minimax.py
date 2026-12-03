from src.adversarial import minimax as mm
from src.adversarial.oyun import PAS, baslangic_durumu, fayda, uygula
from src.core.modeller import AcilVaka, KaynakDurumu, PlanliOperasyon


def ornek_durum():
    a1 = AcilVaka(1, 80.0, ["AMELIYATHANE", "CERRAHI_EKIP"])
    a2 = AcilVaka(2, 60.0, ["YBU_YATAGI"])
    p1 = PlanliOperasyon("P1", 70.0, ["AMELIYATHANE", "CERRAHI_EKIP"])
    p2 = PlanliOperasyon("P2", 50.0, ["YBU_YATAGI"])
    return baslangic_durumu(KaynakDurumu(1, 1, 1, [a1, a2], [p1, p2]))


def test_kaynak_oyunu_en_iyi_hamle():
    hamle, deger, dugum = mm.en_iyi_hamle_minimax(ornek_durum(), 4, fayda)
    assert hamle.id == 1
    assert deger == 30.0
    assert dugum == 23


def test_derinlik_1_rakibin_cevabini_gormez():
    hamle, deger, dugum = mm.en_iyi_hamle_minimax(ornek_durum(), 1, fayda)
    assert hamle.id == 1
    assert deger == 80.0
    assert dugum == 4


def test_min_oyuncusu_en_kucuk_degeri_secer():
    durum = uygula(ornek_durum(), PAS)
    hamle, deger, dugum = mm.en_iyi_hamle_minimax(durum, 4, fayda)
    assert hamle.id == "P1"
    assert deger == -10.0


def test_oyun_bittiyse_hamle_yoktur():
    durum = uygula(uygula(ornek_durum(), PAS), PAS)
    assert mm.en_iyi_hamle_minimax(durum, 4, fayda) == (None, 0.0, 1)


def agaci_coz(monkeypatch, agac):
    yapraklar = []

    def agac_hamleleri(dugum):
        return list(range(len(dugum)))

    def agac_uygula(dugum, hamle):
        return dugum[hamle]

    def yaprak_mi(dugum):
        return not isinstance(dugum, list)

    def yaprak_degeri(dugum):
        yapraklar.append(dugum)
        return dugum

    monkeypatch.setattr(mm, "hamleler", agac_hamleleri)
    monkeypatch.setattr(mm, "uygula", agac_uygula)
    monkeypatch.setattr(mm, "bitti_mi", yaprak_mi)
    monkeypatch.setattr(mm, "fayda", yaprak_degeri)

    sayac = {"dugum": 0}
    deger = mm.minimax(agac, 10, True, yaprak_degeri, sayac)
    return deger, len(yapraklar), sayac["dugum"]


def test_genel_agac(monkeypatch):
    agac = [[3, 12, 8], [2, 4, 6], [14, 5, 2]]
    assert agaci_coz(monkeypatch, agac) == (3, 9, 13)


def test_uc_seviyeli_agac(monkeypatch):
    agac = [[[2, 3], [5, 9]], [[0], [7, 4]], [[2, 1], [5, 6]]]
    assert agaci_coz(monkeypatch, agac) == (3, 11, 21)