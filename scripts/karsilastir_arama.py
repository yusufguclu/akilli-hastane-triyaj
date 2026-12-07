"""Hastane grafinda alti arama algoritmasini karsilastirir.

Calistirma: python -m scripts.karsilastir_arama
"""

from src.core.graf import Graf
from src.core.modeller import GIRIS_NOKTALARI, UNITELER
from src.search.bilgisiz import bfs, dfs, ids, ucs
from src.search.bilgili import astar, greedy
from src.search.sezgisel import manhattan_sezgisel, sld_sezgisel


CIFTLER = [
    ("AMBULANS_RAMPASI", "AMELIYATHANE"),
    ("ANA_GIRIS", "YBU"),
    ("HELIPAD", "ANJIYO"),
    ("ACIL", "LABORATUVAR"),
    ("LABORATUVAR", "YBU"),
]


def algoritmalari_calistir(graf, baslangic, hedef):
    sonuclar = [
        bfs(graf, baslangic, hedef),
        dfs(graf, baslangic, hedef),
        ids(graf, baslangic, hedef),
        ucs(graf, baslangic, hedef),
    ]
    sezgiseller = [
        ("SLD", sld_sezgisel(graf, hedef)),
        ("MANHATTAN", manhattan_sezgisel(graf, hedef)),
    ]
    for ad, h in sezgiseller:
        for algoritma in (greedy, astar):
            sonuc = algoritma(graf, baslangic, hedef, h)
            sonuc.sezgisel = ad
            sonuclar.append(sonuc)
    return sonuclar


def tablo_yazdir(baslangic, hedef, sonuclar):
    print()
    print(baslangic + " -> " + hedef)
    print(f"{'Algoritma':<18}{'Maliyet (sn)':>14}{'Genisletilen':>14}{'Sure (ms)':>11}  Yol")
    for sonuc in sonuclar:
        ad = sonuc.algoritma
        if sonuc.sezgisel is not None:
            ad = ad + "-" + sonuc.sezgisel
        yol = " > ".join(sonuc.yol)
        print(f"{ad:<18}{sonuc.maliyet:>14.0f}{sonuc.genisletilen_dugum_sayisi:>14}"
              f"{sonuc.sure_ms:>11.3f}  {yol}")


def sezgisel_ozeti(graf):
    toplam_ucs = 0
    toplam_sld = 0
    toplam_manhattan = 0
    cift_sayisi = 0
    for baslangic in GIRIS_NOKTALARI + UNITELER:
        for hedef in UNITELER:
            if baslangic == hedef:
                continue
            toplam_ucs += ucs(graf, baslangic, hedef).genisletilen_dugum_sayisi
            toplam_sld += astar(graf, baslangic, hedef,
                                sld_sezgisel(graf, hedef)).genisletilen_dugum_sayisi
            toplam_manhattan += astar(graf, baslangic, hedef,
                                      manhattan_sezgisel(graf, hedef)).genisletilen_dugum_sayisi
            cift_sayisi += 1
    print()
    print(f"{cift_sayisi} cift icin toplam genisletilen dugum sayisi:")
    print(f"  UCS (h = 0)      : {toplam_ucs}")
    print(f"  A* + SLD         : {toplam_sld}")
    print(f"  A* + MANHATTAN   : {toplam_manhattan}")


def main():
    graf = Graf()
    for baslangic, hedef in CIFTLER:
        sonuclar = algoritmalari_calistir(graf, baslangic, hedef)
        tablo_yazdir(baslangic, hedef, sonuclar)
    sezgisel_ozeti(graf)


if __name__ == "__main__":
    main()
