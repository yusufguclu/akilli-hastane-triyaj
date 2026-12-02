from dataclasses import dataclass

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
