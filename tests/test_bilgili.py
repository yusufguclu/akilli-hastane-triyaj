"""Bilgili arama algoritmalari (Greedy, A*) testleri."""

import pytest

from src.search.bilgili import astar, greedy
from tests.test_bilgisiz import BasitGraf


SLAYT_H = {"S": 11.0, "A": 10.4, "B": 6.7, "C": 4.0,
           "D": 8.9, "E": 6.9, "F": 3.0, "G": 0.0}


def slayt_grafi():
    return BasitGraf([
        ("S", "A", 3), ("S", "D", 4), ("A", "B", 4), ("A", "D", 5), ("B", "C", 4),
        ("B", "E", 5), ("D", "E", 2), ("E", "F", 4), ("F", "G", 3),
    ], yonsuz=True)


def slayt_h(dugum_id):
    return SLAYT_H[dugum_id]


def yol_maliyeti(graf, yol):
    toplam = 0
    for i in range(len(yol) - 1):
        for komsu, maliyet in graf.komsular(yol[i]):
            if komsu == yol[i + 1]:
                toplam += maliyet
    return toplam


def test_astar_slayt_grafi():
    graf = slayt_grafi()
    sonuc = astar(graf, "S", "G", slayt_h)
    assert sonuc.algoritma == "ASTAR"
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "D", "E", "F", "G"]
    assert sonuc.maliyet == 13
    assert yol_maliyeti(graf, sonuc.yol) == sonuc.maliyet
    assert sonuc.genisletilen_dugum_sayisi == 5
    assert [adim.genisletilen for adim in sonuc.adimlar] == ["S", "D", "E", "F", "G"]
    assert "A" not in sonuc.adimlar[-1].closed_list

    ilk_open = sonuc.adimlar[0].open_list
    assert [e.dugum for e in ilk_open] == ["D", "A"]
    assert [e.f for e in ilk_open] == pytest.approx([12.9, 13.4])


def test_greedy_slayt_grafi():
    graf = slayt_grafi()
    sonuc = greedy(graf, "S", "G", slayt_h)
    assert sonuc.algoritma == "GREEDY"
    assert sonuc.yol == ["S", "D", "E", "F", "G"]
    assert sonuc.maliyet == 13
    assert [adim.genisletilen for adim in sonuc.adimlar] == ["S", "D", "E", "F", "G"]
    ilk_open = sonuc.adimlar[0].open_list
    assert [(e.dugum, e.f) for e in ilk_open] == [("D", 8.9), ("A", 10.4)]


def kucuk_ornek():
    graf = BasitGraf([("S", "A", 1), ("A", "G", 10), ("S", "B", 3), ("B", "G", 2)],
                     yonsuz=True)
    h = {"S": 2, "A": 1, "B": 2, "G": 0}
    return graf, h


def test_greedy_optimal_degil_astar_optimal():
    graf, h = kucuk_ornek()
    sonuc_greedy = greedy(graf, "S", "G", lambda n: h[n])
    sonuc_astar = astar(graf, "S", "G", lambda n: h[n])
    assert sonuc_greedy.yol == ["S", "A", "G"]
    assert sonuc_greedy.maliyet == 11
    assert sonuc_astar.yol == ["S", "B", "G"]
    assert sonuc_astar.maliyet == 5


def test_astar_yol_silme():
    graf, h = kucuk_ornek()
    sonuc = astar(graf, "S", "G", lambda n: h[n])
    a_sonrasi = {e.dugum: (e.g, e.ata) for e in sonuc.adimlar[1].open_list}
    b_sonrasi = {e.dugum: (e.g, e.ata) for e in sonuc.adimlar[2].open_list}
    assert a_sonrasi["G"] == (11, "A")
    assert b_sonrasi["G"] == (5, "B")
    assert yol_maliyeti(graf, sonuc.yol) == sonuc.maliyet


def test_baslangic_hedef_ayni():
    for algoritma in (greedy, astar):
        sonuc = algoritma(slayt_grafi(), "S", "S", slayt_h)
        assert sonuc.bulundu is True
        assert sonuc.yol == ["S"]
        assert sonuc.maliyet == 0
        assert sonuc.genisletilen_dugum_sayisi == 1


def test_yol_yok():
    graf = BasitGraf([("S", "A", 1), ("G", "B", 1)], yonsuz=True)
    for algoritma in (greedy, astar):
        sonuc = algoritma(graf, "S", "G", lambda n: 0)
        assert sonuc.bulundu is False
        assert sonuc.yol == []
        assert sonuc.genisletilen_dugum_sayisi == 2
