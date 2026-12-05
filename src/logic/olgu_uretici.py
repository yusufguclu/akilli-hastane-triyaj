import json


def kural_tabanini_yukle(dosya_yolu):
    with open(dosya_yolu, encoding="utf-8") as dosya:
        veri = json.load(dosya)
    return veri["esikler"], veri["kurallar"]


def degeri_oku(hasta, triyaj, grup, alan):
    if grup == "hasta":
        return getattr(hasta, alan)
    if grup == "triyaj":
        if triyaj is None:
            return None
        return getattr(triyaj, alan)
    grup_nesnesi = getattr(hasta, grup)
    return getattr(grup_nesnesi, alan)


def karsilastir(deger, operator, esik_degeri):
    if operator == ">":
        return deger > esik_degeri
    if operator == ">=":
        return deger >= esik_degeri
    if operator == "<":
        return deger < esik_degeri
    if operator == "<=":
        return deger <= esik_degeri
    if operator == "==":
        return deger == esik_degeri
    raise ValueError("Bilinmeyen operator: " + operator)


def olgulari_uret(hasta, triyaj, esikler):
    olgular = set()
    aciklamalar = []
    for esik in esikler:
        deger = degeri_oku(hasta, triyaj, esik["grup"], esik["alan"])
        if deger is None:
            continue
        if karsilastir(deger, esik["operator"], esik["deger"]):
            olgular.add(esik["olgu"])
            aciklamalar.append(f"{esik['alan']} {deger} {esik['operator']} {esik['deger']} -> {esik['olgu']}")
    return olgular, aciklamalar
