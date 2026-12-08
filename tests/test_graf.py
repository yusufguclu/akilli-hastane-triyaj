from src.core.graf import Graf


def test_dugum_sayisi():
    g = Graf()
    assert len(g.dugumler) == 35


def test_kenar_sayisi():
    g = Graf()
    assert len(g.kenarlar) == 46


def test_cift_yonlu():
    g = Graf()

    for a in g.dugumler:
        for b, maliyet in g.komsular(a):
            assert (a, maliyet) in g.komsular(b)


def test_kenar_ac_kapat():
    g = Graf()

    g.kenar_kapat("ACIL", "ASN_A_K0")
    assert ("ASN_A_K0", 15) not in g.komsular("ACIL")
    assert ("ACIL", 15) not in g.komsular("ASN_A_K0")

    g.kenar_ac("ACIL", "ASN_A_K0")
    assert ("ASN_A_K0", 15) in g.komsular("ACIL")
    assert ("ACIL", 15) in g.komsular("ASN_A_K0")


def test_maliyetler():
    g = Graf()

    for kenar in g.kenarlar:
        assert kenar["maliyet"] > 0


def test_sezgisel_uyum():
    g = Graf()

    for kenar in g.kenarlar:
        a = g.dugum(kenar["a"])
        b = g.dugum(kenar["b"])

        mesafe = abs(a["x"] - b["x"]) + abs(a["y"] - b["y"])
        kat_farki = abs(a["kat"] - b["kat"])

        assert kenar["maliyet"] >= mesafe + 25 * kat_farki


def test_ana_giris_acilden_uzakta():
    from src.search.bilgisiz import ucs

    sonuc = ucs(Graf(), "ANA_GIRIS", "ACIL")

    assert sonuc.maliyet == 90
    assert "POLIKLINIK" in sonuc.yol
