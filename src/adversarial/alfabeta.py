import math
import time
from src.adversarial.oyun import OyunDurumu, baslangic_durumu, hamleler, uygula, bitti_mi, fayda
from src.adversarial.minimax import en_iyi_hamle_minimax
from src.adversarial.degerlendirme import statik_degerlendirme


def sirali_hamleler(durum: OyunDurumu, max_mi: bool, degerlendir) -> list:
    """Hamleleri e(p)'ye gore siralar: MAX icin azalan, MIN icin artan."""
    puanli = []
    for hamle in hamleler(durum):
        puanli.append((degerlendir(uygula(durum, hamle)), hamle))

    puanli.sort(key=lambda ikili: ikili[0], reverse=max_mi)

    sonuc = []
    for puan, hamle in puanli:
        sonuc.append(hamle)
    return sonuc


def hamle_listesi(durum: OyunDurumu, max_mi: bool, degerlendir, sirali: bool) -> list:
    if sirali:
        return sirali_hamleler(durum, max_mi, degerlendir)
    return hamleler(durum)


def alfabeta(durum: OyunDurumu, derinlik: int, alpha: float, beta: float, max_mi: bool,
             degerlendir, sayac: dict, sirali: bool = False) -> float:
    """Durumun degerini alfa-beta budamasi ile hesaplar."""
    sayac["dugum"] += 1

    if bitti_mi(durum):
        return fayda(durum)
    if derinlik == 0:
        return degerlendir(durum)

    liste = hamle_listesi(durum, max_mi, degerlendir, sirali)

    if max_mi:
        en_iyi = -math.inf
        for i in range(len(liste)):
            deger = alfabeta(uygula(durum, liste[i]), derinlik - 1, alpha, beta, False,
                             degerlendir, sayac, sirali)
            en_iyi = max(en_iyi, deger)
            alpha = max(alpha, en_iyi)
            if alpha >= beta:
                sayac["budanan"] += len(liste) - i - 1
                break
        return en_iyi
    else:
        en_iyi = math.inf
        for i in range(len(liste)):
            deger = alfabeta(uygula(durum, liste[i]), derinlik - 1, alpha, beta, True,
                             degerlendir, sayac, sirali)
            en_iyi = min(en_iyi, deger)
            beta = min(beta, en_iyi)
            if alpha >= beta:
                sayac["budanan"] += len(liste) - i - 1
                break
        return en_iyi


def en_iyi_hamle_alfabeta(durum: OyunDurumu, derinlik_siniri: int, degerlendir,
                          sirali: bool = False) -> tuple:
    """En iyi hamleyi, degerini, ziyaret edilen dugum sayisini ve budanan dal sayisini dondurur."""
    sayac = {"dugum": 1, "budanan": 0}

    if bitti_mi(durum):
        return None, fayda(durum), sayac["dugum"], sayac["budanan"]

    max_mi = durum.sira_max_mi
    alpha = -math.inf
    beta = math.inf
    en_iyi_hamle = None
    if max_mi:
        en_iyi_deger = -math.inf
    else:
        en_iyi_deger = math.inf

    for hamle in hamle_listesi(durum, max_mi, degerlendir, sirali):
        yeni = uygula(durum, hamle)
        deger = alfabeta(yeni, derinlik_siniri - 1, alpha, beta, not max_mi, degerlendir, sayac, sirali)
        if max_mi and deger > en_iyi_deger:
            en_iyi_deger = deger
            en_iyi_hamle = hamle
            alpha = max(alpha, deger)
        elif not max_mi and deger < en_iyi_deger:
            en_iyi_deger = deger
            en_iyi_hamle = hamle
            beta = min(beta, deger)

    return en_iyi_hamle, en_iyi_deger, sayac["dugum"], sayac["budanan"]


def budama_analizi(kaynak_durumu, derinlik_siniri: int, sirali: bool = False) -> dict:
    """Ayni oyun agacinda Minimax ile alfa-beta'yi karsilastirir."""
    durum = baslangic_durumu(kaynak_durumu)

    baslangic = time.perf_counter()
    mm_hamle, mm_deger, mm_dugum = en_iyi_hamle_minimax(durum, derinlik_siniri, statik_degerlendirme)
    minimax_sure_ms = (time.perf_counter() - baslangic) * 1000

    baslangic = time.perf_counter()
    ab_hamle, ab_deger, ab_dugum, budanan_dal = en_iyi_hamle_alfabeta(
        durum, derinlik_siniri, statik_degerlendirme, sirali)
    alfabeta_sure_ms = (time.perf_counter() - baslangic) * 1000

    budanan_dugum = mm_dugum - ab_dugum
    tasarruf = 100 * budanan_dugum / mm_dugum

    return {
        "minimax_dugum_sayisi": mm_dugum,
        "alfabeta_dugum_sayisi": ab_dugum,
        "budanan_dugum_sayisi": budanan_dugum,
        "budanan_dal_sayisi": budanan_dal,
        "tasarruf_yuzdesi": round(tasarruf, 2),
        "minimax_sure_ms": minimax_sure_ms,
        "alfabeta_sure_ms": alfabeta_sure_ms,
        "ayni_karar_mi": mm_deger == ab_deger and mm_hamle == ab_hamle,
        "en_iyi_hamle": ab_hamle,
        "deger": ab_deger,
        "derinlik_siniri": derinlik_siniri,
    }
