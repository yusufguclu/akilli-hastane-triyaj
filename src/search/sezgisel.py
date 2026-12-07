"""Bilgili arama icin sezgisel fonksiyonlar. Birim: saniye."""

import math

from src.search.bilgisiz import ucs


def robot_max_hiz(graf):
    en_yuksek = 0.0
    for kenar in graf.kenarlar:
        a = graf.dugum(kenar["a"])
        b = graf.dugum(kenar["b"])
        if a["kat"] != b["kat"]:
            continue
        mesafe = math.sqrt((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2)
        hiz = mesafe / kenar["maliyet"]
        if hiz > en_yuksek:
            en_yuksek = hiz
    return en_yuksek


def en_hizli_kat_gecisi(graf):
    en_kisa = None
    for kenar in graf.kenarlar:
        a = graf.dugum(kenar["a"])
        b = graf.dugum(kenar["b"])
        kat_farki = abs(a["kat"] - b["kat"])
        if kat_farki == 0:
            continue
        sure = kenar["maliyet"] / kat_farki
        if en_kisa is None or sure < en_kisa:
            en_kisa = sure
    if en_kisa is None:
        return 0.0
    return en_kisa


def manhattan_sezgisel(graf, hedef):
    hiz = robot_max_hiz(graf)
    kat_suresi = en_hizli_kat_gecisi(graf)
    hedef_dugum = graf.dugum(hedef)

    def h(dugum_id):
        n = graf.dugum(dugum_id)
        yatay = abs(n["x"] - hedef_dugum["x"]) + abs(n["y"] - hedef_dugum["y"])
        kat_farki = abs(n["kat"] - hedef_dugum["kat"])
        return yatay / hiz + kat_farki * kat_suresi

    return h


def sld_sezgisel(graf, hedef):
    hiz = robot_max_hiz(graf)
    kat_suresi = en_hizli_kat_gecisi(graf)
    hedef_dugum = graf.dugum(hedef)

    def h(dugum_id):
        n = graf.dugum(dugum_id)
        dx = n["x"] - hedef_dugum["x"]
        dy = n["y"] - hedef_dugum["y"]
        yatay = math.sqrt(dx ** 2 + dy ** 2)
        kat_farki = abs(n["kat"] - hedef_dugum["kat"])
        return yatay / hiz + kat_farki * kat_suresi

    return h


def kabul_edilebilir_mi(graf, hedef, h):
    for dugum_id in graf.dugumler:
        gercek = ucs(graf, dugum_id, hedef)
        if not gercek.bulundu:
            continue
        # Bolme isleminden gelen kucuk yuvarlama farki asim sayilmaz.
        if h(dugum_id) > gercek.maliyet + 1e-9:
            return False
    return True
