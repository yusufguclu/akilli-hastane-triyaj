from dataclasses import dataclass
from src.core.modeller import KaynakDurumu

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

kaynak = KaynakDurumu(1, 1, 1)
print(baslangic_durumu(kaynak))