import math
from src.adversarial.oyun import OyunDurumu, hamleler, uygula, bitti_mi, fayda


def minimax(durum: OyunDurumu, derinlik: int, max_mi: bool, degerlendir, sayac: dict) -> float:
    """Durumun minimax degerini hesaplar."""
    sayac["dugum"] += 1

    if bitti_mi(durum):
        return fayda(durum)
    if derinlik == 0:
        return degerlendir(durum)

    if max_mi:
        en_iyi = -math.inf
        for hamle in hamleler(durum):
            deger = minimax(uygula(durum, hamle), derinlik - 1, False, degerlendir, sayac)
            en_iyi = max(en_iyi, deger)
        return en_iyi
    else:
        en_iyi = math.inf
        for hamle in hamleler(durum):
            deger = minimax(uygula(durum, hamle), derinlik - 1, True, degerlendir, sayac)
            en_iyi = min(en_iyi, deger)
        return en_iyi


def en_iyi_hamle_minimax(durum: OyunDurumu, derinlik_siniri: int, degerlendir) -> tuple:
    """En iyi hamleyi, degerini ve ziyaret edilen dugum sayisini dondurur."""
    sayac = {"dugum": 1}

    if bitti_mi(durum):
        return None, fayda(durum), sayac["dugum"]

    max_mi = durum.sira_max_mi
    en_iyi_hamle = None
    if max_mi:
        en_iyi_deger = -math.inf
    else:
        en_iyi_deger = math.inf

    for hamle in hamleler(durum):
        yeni = uygula(durum, hamle)
        deger = minimax(yeni, derinlik_siniri - 1, not max_mi, degerlendir, sayac)
        if max_mi and deger > en_iyi_deger:
            en_iyi_deger = deger
            en_iyi_hamle = hamle
        elif not max_mi and deger < en_iyi_deger:
            en_iyi_deger = deger
            en_iyi_hamle = hamle

    return en_iyi_hamle, en_iyi_deger, sayac["dugum"]


