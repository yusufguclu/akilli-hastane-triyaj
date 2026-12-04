"""Bilgisiz arama algoritmalari: BFS, DFS, IDS, UCS."""

from collections import deque
import heapq
import time

from src.core.modeller import AramaAdimi, AramaSonucu, ListeElemani


def yol_olustur(atalar, hedef):
    yol = []
    dugum = hedef
    while dugum is not None:
        yol.append(dugum)
        dugum = atalar[dugum]
    yol.reverse()
    return yol


def bfs(graf, baslangic, hedef):
    baslangic_zamani = time.perf_counter()

    open_list = deque([ListeElemani(dugum=baslangic, g=0.0, ata=None)])
    closed_list = []
    gorulen = {baslangic}
    atalar = {baslangic: None}
    adimlar = []

    while open_list:
        mevcut = open_list.popleft()
        closed_list.append(mevcut.dugum)

        if mevcut.dugum == hedef:
            adimlar.append(AramaAdimi(
                genisletilen=mevcut.dugum,
                open_list=list(open_list),
                closed_list=list(closed_list),
            ))
            sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
            return AramaSonucu(
                algoritma="BFS",
                bulundu=True,
                yol=yol_olustur(atalar, hedef),
                maliyet=mevcut.g,
                genisletilen_dugum_sayisi=len(closed_list),
                sure_ms=sure_ms,
                adimlar=adimlar,
            )

        for komsu, kenar_maliyeti in graf.komsular(mevcut.dugum):
            if komsu not in gorulen:
                gorulen.add(komsu)
                atalar[komsu] = mevcut.dugum
                open_list.append(ListeElemani(
                    dugum=komsu,
                    g=mevcut.g + kenar_maliyeti,
                    ata=mevcut.dugum,
                ))

        adimlar.append(AramaAdimi(
            genisletilen=mevcut.dugum,
            open_list=list(open_list),
            closed_list=list(closed_list),
        ))

    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma="BFS",
        bulundu=False,
        genisletilen_dugum_sayisi=len(closed_list),
        sure_ms=sure_ms,
        adimlar=adimlar,
    )


def dfs(graf, baslangic, hedef):
    baslangic_zamani = time.perf_counter()

    # Yiginin son elemani tepesidir (LIFO).
    open_list = [ListeElemani(dugum=baslangic, g=0.0, ata=None)]
    closed_list = []
    gorulen = {baslangic}
    atalar = {baslangic: None}
    adimlar = []

    while open_list:
        mevcut = open_list.pop()
        closed_list.append(mevcut.dugum)

        if mevcut.dugum == hedef:
            adimlar.append(AramaAdimi(
                genisletilen=mevcut.dugum,
                open_list=list(reversed(open_list)),
                closed_list=list(closed_list),
            ))
            sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
            return AramaSonucu(
                algoritma="DFS",
                bulundu=True,
                yol=yol_olustur(atalar, hedef),
                maliyet=mevcut.g,
                genisletilen_dugum_sayisi=len(closed_list),
                sure_ms=sure_ms,
                adimlar=adimlar,
            )

        for komsu, kenar_maliyeti in reversed(graf.komsular(mevcut.dugum)):
            if komsu not in gorulen:
                gorulen.add(komsu)
                atalar[komsu] = mevcut.dugum
                open_list.append(ListeElemani(
                    dugum=komsu,
                    g=mevcut.g + kenar_maliyeti,
                    ata=mevcut.dugum,
                ))

        adimlar.append(AramaAdimi(
            genisletilen=mevcut.dugum,
            open_list=list(reversed(open_list)),
            closed_list=list(closed_list),
        ))

    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma="DFS",
        bulundu=False,
        genisletilen_dugum_sayisi=len(closed_list),
        sure_ms=sure_ms,
        adimlar=adimlar,
    )


def derinlik_sinirli_arama(graf, baslangic, hedef, sinir, adimlar):
    open_list = [(ListeElemani(dugum=baslangic, g=0.0, ata=None), 0)]
    closed_list = []
    en_iyi_derinlik = {baslangic: 0}
    atalar = {}
    kesildi = False

    while open_list:
        mevcut, derinlik = open_list.pop()
        if derinlik > en_iyi_derinlik[mevcut.dugum]:
            continue

        closed_list.append(mevcut.dugum)
        atalar[mevcut.dugum] = mevcut.ata

        if mevcut.dugum == hedef:
            adimlar.append(AramaAdimi(
                genisletilen=mevcut.dugum,
                open_list=[
                    eleman for eleman, d in reversed(open_list)
                    if d == en_iyi_derinlik[eleman.dugum]
                ],
                closed_list=list(closed_list),
            ))
            return yol_olustur(atalar, hedef), mevcut.g, False

        if derinlik < sinir:
            yeni_derinlik = derinlik + 1
            for komsu, kenar_maliyeti in reversed(graf.komsular(mevcut.dugum)):
                if komsu not in en_iyi_derinlik or yeni_derinlik < en_iyi_derinlik[komsu]:
                    en_iyi_derinlik[komsu] = yeni_derinlik
                    open_list.append((
                        ListeElemani(
                            dugum=komsu,
                            g=mevcut.g + kenar_maliyeti,
                            ata=mevcut.dugum,
                        ),
                        yeni_derinlik,
                    ))
        else:
            for komsu, _ in graf.komsular(mevcut.dugum):
                if komsu not in en_iyi_derinlik or derinlik + 1 < en_iyi_derinlik[komsu]:
                    kesildi = True
                    break

        adimlar.append(AramaAdimi(
            genisletilen=mevcut.dugum,
            open_list=[
                eleman for eleman, d in reversed(open_list)
                if d == en_iyi_derinlik[eleman.dugum]
            ],
            closed_list=list(closed_list),
        ))

    return None, 0.0, kesildi


def ids(graf, baslangic, hedef, max_derinlik=50):
    baslangic_zamani = time.perf_counter()
    adimlar = []

    for sinir in range(max_derinlik + 1):
        yol, maliyet, kesildi = derinlik_sinirli_arama(graf, baslangic, hedef, sinir, adimlar)
        if yol is not None:
            sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
            return AramaSonucu(
                algoritma="IDS",
                bulundu=True,
                yol=yol,
                maliyet=maliyet,
                genisletilen_dugum_sayisi=len(adimlar),
                sure_ms=sure_ms,
                adimlar=adimlar,
            )
        if not kesildi:
            break

    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma="IDS",
        bulundu=False,
        genisletilen_dugum_sayisi=len(adimlar),
        sure_ms=sure_ms,
        adimlar=adimlar,
    )


def sirali_open_listesi(open_kayitlari):
    sirali = sorted(open_kayitlari.values(), key=lambda kayit: (kayit[1].g, kayit[0]))
    return [eleman for _, eleman in sirali]


def ucs(graf, baslangic, hedef):
    baslangic_zamani = time.perf_counter()

    sira = 0
    kuyruk = [(0.0, sira, baslangic)]
    en_iyi_g = {baslangic: 0.0}
    atalar = {baslangic: None}
    open_kayitlari = {
        baslangic: (sira, ListeElemani(dugum=baslangic, g=0.0, f=0.0, ata=None)),
    }
    closed_list = []
    closed_set = set()
    adimlar = []

    while kuyruk:
        g, _, dugum = heapq.heappop(kuyruk)
        if dugum in closed_set or g > en_iyi_g[dugum]:
            continue

        open_kayitlari.pop(dugum, None)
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
                algoritma="UCS",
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
                sira += 1
                heapq.heappush(kuyruk, (yeni_g, sira, komsu))
                open_kayitlari[komsu] = (
                    sira,
                    ListeElemani(dugum=komsu, g=yeni_g, f=yeni_g, ata=dugum),
                )

        adimlar.append(AramaAdimi(
            genisletilen=dugum,
            open_list=sirali_open_listesi(open_kayitlari),
            closed_list=list(closed_list),
        ))

    sure_ms = (time.perf_counter() - baslangic_zamani) * 1000
    return AramaSonucu(
        algoritma="UCS",
        bulundu=False,
        genisletilen_dugum_sayisi=len(closed_list),
        sure_ms=sure_ms,
        adimlar=adimlar,
    )
