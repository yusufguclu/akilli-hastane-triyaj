from dataclasses import dataclass
from src.core.modeller import KaynakDurumu
PAS = "PAS"

@dataclass
class OyunDurumu:
    """Kaynak paylasim oyununun o anki durumunu tutar (Hafta 6, slayt 12)."""
    bos_kaynaklar: dict
    bekleyen_acil: list 
    bekleyen_planli: list 
    sira_max_mi: bool
    ust_uste_pas: int
    max_puan: float
    min_puan: float  


def baslangic_durumu(kaynak_durumu: KaynakDurumu) -> OyunDurumu:
    """Hastanenin kaynak durumundan oyunun ilk durumunu olusturur (Hafta 6, slayt 12)."""
    bos_kaynaklar = {
        "YBU_YATAGI": kaynak_durumu.bos_ybu_yatagi,
        "AMELIYATHANE": kaynak_durumu.bos_ameliyathane,
        "CERRAHI_EKIP": kaynak_durumu.musait_cerrahi_ekip,
    }
    return OyunDurumu(
        bos_kaynaklar=bos_kaynaklar,
        bekleyen_acil=list(kaynak_durumu.acil_vakalar),
        bekleyen_planli=list(kaynak_durumu.planli_operasyonlar),
        sira_max_mi=True,
        ust_uste_pas=0,
        max_puan=0.0,
        min_puan=0.0,
    )

def kaynak_yeterli_mi(bos_kaynaklar: dict, gereken_kaynak: list) -> bool:
    """Gereken kaynaklarin hepsi bossa True dondurur (Hafta 6, slayt 12)."""
    for kaynak in gereken_kaynak:
        if bos_kaynaklar[kaynak] <= 0:
            return False
    return True


def hamleler(durum: OyunDurumu) -> list:
    """Sirasi gelen oyuncunun yapabilecegi hamleleri listeler (Hafta 6, slayt 12)."""
    if durum.sira_max_mi:
        bekleyenler = durum.bekleyen_acil
    else:
        bekleyenler = durum.bekleyen_planli

    sonuc = []
    for vaka in bekleyenler:
        if kaynak_yeterli_mi(durum.bos_kaynaklar, vaka.gereken_kaynak):
            sonuc.append(vaka)

    sonuc.append(PAS)
    return sonuc



def uygula(durum: OyunDurumu, hamle) -> OyunDurumu:
    """Hamleyi uygular ve yeni durumu dondurur, eski durum degismez (Hafta 6, slayt 12)."""
    yeni_kaynaklar = dict(durum.bos_kaynaklar)
    yeni_acil = list(durum.bekleyen_acil)
    yeni_planli = list(durum.bekleyen_planli)
    yeni_max_puan = durum.max_puan
    yeni_min_puan = durum.min_puan

    if hamle == PAS:
        yeni_pas = durum.ust_uste_pas + 1
    else:
        yeni_pas = 0
        for kaynak in hamle.gereken_kaynak:
            yeni_kaynaklar[kaynak] -= 1

        if durum.sira_max_mi:
            yeni_acil.remove(hamle)
            yeni_max_puan += hamle.aciliyet
        else:
            yeni_planli.remove(hamle)
            yeni_min_puan += hamle.oncelik

    return OyunDurumu(
        bos_kaynaklar=yeni_kaynaklar,
        bekleyen_acil=yeni_acil,
        bekleyen_planli=yeni_planli,
        sira_max_mi=not durum.sira_max_mi,
        ust_uste_pas=yeni_pas,
        max_puan=yeni_max_puan,
        min_puan=yeni_min_puan,
    )

def atama_yapabilir_mi(bos_kaynaklar: dict, bekleyenler: list) -> bool:
    """Bekleyen vakalardan en az biri atanabiliyorsa True dondurur."""
    for vaka in bekleyenler:
        if kaynak_yeterli_mi(bos_kaynaklar, vaka.gereken_kaynak):
            return True
    return False


def bitti_mi(durum: OyunDurumu) -> bool:
    """Oyunun bitip bitmedigini kontrol eder (Hafta 6, slayt 12)."""
    if durum.ust_uste_pas >= 2:
        return True

    max_oynar = atama_yapabilir_mi(durum.bos_kaynaklar, durum.bekleyen_acil)
    min_oynar = atama_yapabilir_mi(durum.bos_kaynaklar, durum.bekleyen_planli)
    return not max_oynar and not min_oynar


def fayda(durum: OyunDurumu) -> float:
    """MAX'in puani eksi MIN'in puani (Hafta 6, slayt 12)."""
    return durum.max_puan - durum.min_puan

