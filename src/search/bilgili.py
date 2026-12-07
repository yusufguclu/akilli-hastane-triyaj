"""Bilgili arama algoritmalari: Greedy Best-First, A*."""

import heapq
import time

from src.core.modeller import AramaAdimi, AramaSonucu, ListeElemani
from src.search.bilgisiz import yol_olustur


def f_hesapla(algoritma, g, h_degeri):
    if algoritma == "GREEDY":
        return h_degeri
    return g + h_degeri


def sirali_open_listesi(open_kayitlari):
    sirali = sorted(open_kayitlari.values(), key=lambda kayit: (kayit[1].f, kayit[0]))
    return [eleman for _, eleman in sirali]


def en_iyi_once_ara(graf, baslangic, hedef, h, algoritma):
    baslangic_zamani = time.perf_counter()

    sira = 0
    h_baslangic = h(baslangic)
    f_baslangic = f_hesapla(algoritma, 0.0, h_baslangic)
    kuyruk = [(f_baslangic, sira, baslangic, 0.0)]
    en_iyi_g = {baslangic: 0.0}
    atalar = {baslangic: None}
    open_kayitlari = {
        baslangic: (sira, ListeElemani(dugum=baslangic, g=0.0, h=h_baslangic,
                                       f=f_baslangic, ata=None)),
    }
    closed_list = []
    closed_set = set()
    adimlar = []

    while kuyruk:
        f, _, dugum, g = heapq.heappop(kuyruk)
        if dugum in closed_set or g > en_iyi_g[dugum]:
            continue

        open_kayitlari.pop(dugum)
        closed_set.add(dugum)
        closed_list.append(dugum)

        if dugum == hedef:
            adimlar.append(AramaAdimi(
                genisletilen=dugum,
                open_list=sirali_open_listesi(open_kayitlari),
                closed_list=list(closed_list),
            ))
            sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
            return AramaSonucu(
                algoritma=algoritma,
                bulundu=True,
                yol=yol_olustur(atalar, hedef),
                maliyet=g,
                genisletilen_dugum_sayisi=len(closed_list),
                sure_ms=sure_ms,
                adimlar=adimlar,
            )

        for komsu, kenar_maliyeti in graf.komsular(dugum):
            if komsu in closed_set:
                continue
            yeni_g = g + kenar_maliyeti
            if komsu not in en_iyi_g or yeni_g < en_iyi_g[komsu]:
                en_iyi_g[komsu] = yeni_g
                atalar[komsu] = dugum
                h_komsu = h(komsu)
                yeni_f = f_hesapla(algoritma, yeni_g, h_komsu)
                sira += 1
                heapq.heappush(kuyruk, (yeni_f, sira, komsu, yeni_g))
                open_kayitlari[komsu] = (sira, ListeElemani(
                    dugum=komsu, g=yeni_g, h=h_komsu, f=yeni_f, ata=dugum,
                ))

        adimlar.append(AramaAdimi(
            genisletilen=dugum,
            open_list=sirali_open_listesi(open_kayitlari),
            closed_list=list(closed_list),
        ))

    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma=algoritma,
        bulundu=False,
        genisletilen_dugum_sayisi=len(closed_list),
        sure_ms=sure_ms,
        adimlar=adimlar,
    )


def greedy(graf, baslangic, hedef, h):
    return en_iyi_once_ara(graf, baslangic, hedef, h, "GREEDY")


def astar(graf, baslangic, hedef, h):
    return en_iyi_once_ara(graf, baslangic, hedef, h, "ASTAR")
