"""Bilgisiz arama algoritmalari (BFS, DFS, IDS, UCS) testleri."""

from src.search.bilgisiz import bfs, dfs, ids, ucs


class BasitGraf:
    """Algoritmalari bagimsiz test etmek icin yalnizca komsular() sunan kucuk graf."""

    def __init__(self, kenarlar, yonsuz=False):
        self.komsu_haritasi = {}
        for a, b, maliyet in kenarlar:
            self.komsu_haritasi.setdefault(a, []).append((b, maliyet))
            if yonsuz:
                self.komsu_haritasi.setdefault(b, []).append((a, maliyet))

    def komsular(self, dugum_id):
        return self.komsu_haritasi.get(dugum_id, [])


def yonlu_test_grafi():
    return BasitGraf([
        ("S", "A", 1), ("S", "B", 5), ("S", "C", 8),
        ("A", "D", 3), ("A", "E", 7), ("A", "G", 9),
        ("B", "G", 4),
        ("C", "G", 5),
    ])


# --- BFS testleri ---

def test_bfs_yonlu_graf():
    sonuc = bfs(yonlu_test_grafi(), "S", "G")
    assert sonuc.algoritma == "BFS"
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "A", "G"]
    assert sonuc.maliyet == 10
    assert sonuc.genisletilen_dugum_sayisi == 7
    assert [adim.genisletilen for adim in sonuc.adimlar] == ["S", "A", "B", "C", "D", "E", "G"]
    # Graf aramasinda G OPEN'a yalnizca bir kez eklenir.
    ikinci_adim_open = [eleman.dugum for eleman in sonuc.adimlar[1].open_list]
    ucuncu_adim_open = [eleman.dugum for eleman in sonuc.adimlar[2].open_list]
    assert ikinci_adim_open == ["B", "C", "D", "E", "G"]
    assert ucuncu_adim_open == ["C", "D", "E", "G"]


def test_bfs_baslangic_hedef_ayni():
    sonuc = bfs(yonlu_test_grafi(), "S", "S")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S"]
    assert sonuc.maliyet == 0
    assert sonuc.genisletilen_dugum_sayisi == 1
    assert len(sonuc.adimlar) == 1


def test_bfs_yol_yok():
    sonuc = bfs(yonlu_test_grafi(), "G", "S")
    assert sonuc.bulundu is False
    assert sonuc.yol == []
    assert sonuc.maliyet == 0


def test_bfs_dongulu_graf():
    graf = BasitGraf([("A", "B", 2), ("B", "C", 3), ("C", "A", 1), ("C", "D", 4)], yonsuz=True)
    sonuc = bfs(graf, "A", "D")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["A", "C", "D"]
    assert sonuc.maliyet == 5


# --- DFS testleri ---

def test_dfs_yonlu_graf():
    sonuc = dfs(yonlu_test_grafi(), "S", "G")
    assert sonuc.algoritma == "DFS"
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "A", "G"]
    assert sonuc.maliyet == 10
    assert sonuc.genisletilen_dugum_sayisi == 5
    assert [adim.genisletilen for adim in sonuc.adimlar] == ["S", "A", "D", "E", "G"]
    ilk_adim_open = [eleman.dugum for eleman in sonuc.adimlar[0].open_list]
    ikinci_adim_open = [eleman.dugum for eleman in sonuc.adimlar[1].open_list]
    assert ilk_adim_open == ["A", "B", "C"]
    assert ikinci_adim_open == ["D", "E", "G", "B", "C"]


def test_dfs_baslangic_hedef_ayni():
    sonuc = dfs(yonlu_test_grafi(), "S", "S")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S"]
    assert sonuc.maliyet == 0
    assert sonuc.genisletilen_dugum_sayisi == 1


def test_dfs_yol_yok():
    sonuc = dfs(yonlu_test_grafi(), "G", "S")
    assert sonuc.bulundu is False
    assert sonuc.yol == []
    assert sonuc.maliyet == 0


def test_dfs_optimal_degil_derin_yolu_secebilir():
    # S->A->C->G derinlik 3, S->B->G derinlik 2; DFS once A dalina indigi icin uzun yolu bulur.
    graf = BasitGraf([
        ("S", "A", 1), ("S", "B", 1),
        ("A", "C", 1), ("C", "G", 1),
        ("B", "G", 1),
    ])
    sonuc = dfs(graf, "S", "G")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "A", "C", "G"]
    assert sonuc.maliyet == 3


# --- IDS testleri ---

def test_ids_yonlu_graf():
    sonuc = ids(yonlu_test_grafi(), "S", "G")
    assert sonuc.algoritma == "IDS"
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "A", "G"]
    assert sonuc.maliyet == 10
    # sinir 0: [S], sinir 1: [S, A, B, C], sinir 2: [S, A, D, E, G] -> toplam 10 genisletme
    assert sonuc.genisletilen_dugum_sayisi == 10
    assert [adim.genisletilen for adim in sonuc.adimlar] == [
        "S",
        "S", "A", "B", "C",
        "S", "A", "D", "E", "G",
    ]


def test_ids_sig_cozumu_bulur_dfs_farki():
    # DFS'in 3 adimda buldugu bu grafta IDS derinlik 2'deki kisa yolu bulur.
    graf = BasitGraf([
        ("S", "A", 1), ("S", "B", 1),
        ("A", "C", 1), ("C", "G", 1),
        ("B", "G", 1),
    ])
    sonuc = ids(graf, "S", "G")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "B", "G"]
    assert sonuc.maliyet == 2


def test_ids_baslangic_hedef_ayni():
    sonuc = ids(yonlu_test_grafi(), "S", "S")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S"]
    assert sonuc.maliyet == 0
    assert sonuc.genisletilen_dugum_sayisi == 1


def test_ids_max_derinlik_yetmezse_bulamaz():
    sonuc = ids(yonlu_test_grafi(), "S", "G", max_derinlik=1)
    assert sonuc.bulundu is False
    assert sonuc.yol == []


def test_ids_dongulu_grafta_ulasilamayan_hedefte_durur():
    graf = BasitGraf([("A", "B", 1), ("B", "A", 1)])
    sonuc = ids(graf, "A", "Z", max_derinlik=50)
    assert sonuc.bulundu is False
    assert sonuc.genisletilen_dugum_sayisi < 10


# --- UCS testleri ---

def test_ucs_yonlu_graf():
    sonuc = ucs(yonlu_test_grafi(), "S", "G")
    assert sonuc.algoritma == "UCS"
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "B", "G"]
    assert sonuc.maliyet == 9
    assert sonuc.genisletilen_dugum_sayisi == 7
    assert [adim.genisletilen for adim in sonuc.adimlar] == ["S", "A", "D", "B", "C", "E", "G"]
    # Ilk adimda OPEN elemanlarinin g ve f alanlari dolu olmali.
    ilk_open = sonuc.adimlar[0].open_list
    assert [(e.dugum, e.g, e.f, e.ata) for e in ilk_open] == [
        ("A", 1.0, 1.0, "S"),
        ("B", 5.0, 5.0, "S"),
        ("C", 8.0, 8.0, "S"),
    ]


def test_ucs_iyilestirme_guncellemesi():
    graf = BasitGraf([
        ("S", "A", 1), ("A", "B", 1), ("S", "C", 5),
        ("B", "C", 1), ("B", "G", 100), ("C", "D", 5),
        ("D", "E", 5), ("E", "F", 5), ("F", "G", 5),
    ], yonsuz=True)
    sonuc = ucs(graf, "S", "G")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "A", "B", "C", "D", "E", "F", "G"]
    assert sonuc.maliyet == 23

    # S genisletilince C(5, ata=S), B genisletilince C(3, ata=B) ve G(102, ata=B),
    # F genisletilince G(23, ata=F) olarak guncellenmis olmali.
    adim_by_dugum = {adim.genisletilen: adim for adim in sonuc.adimlar}
    s_open = {e.dugum: (e.g, e.ata) for e in adim_by_dugum["S"].open_list}
    b_open = {e.dugum: (e.g, e.ata) for e in adim_by_dugum["B"].open_list}
    f_open = {e.dugum: (e.g, e.ata) for e in adim_by_dugum["F"].open_list}
    assert s_open["C"] == (5.0, "S")
    assert b_open["C"] == (3.0, "B")
    assert b_open["G"] == (102.0, "B")
    assert f_open["G"] == (23.0, "F")


def test_ucs_baslangic_hedef_ayni():
    sonuc = ucs(yonlu_test_grafi(), "S", "S")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S"]
    assert sonuc.maliyet == 0
    assert sonuc.genisletilen_dugum_sayisi == 1


def test_ucs_yol_yok():
    sonuc = ucs(yonlu_test_grafi(), "G", "S")
    assert sonuc.bulundu is False
    assert sonuc.yol == []
    assert sonuc.maliyet == 0


def test_ucs_esit_maliyette_once_eklenen_once_cikar():
    graf = BasitGraf([
        ("S", "A", 2), ("S", "B", 2),
        ("A", "G", 3), ("B", "G", 3),
    ])
    sonuc = ucs(graf, "S", "G")
    assert sonuc.bulundu is True
    assert sonuc.yol == ["S", "A", "G"]
    assert sonuc.maliyet == 5
    assert [adim.genisletilen for adim in sonuc.adimlar] == ["S", "A", "B", "G"]
