"""
Bulanık triyaj — modülün dışarıya açılan tek fonksiyonu (Modül 5).

Akış: bulanıklaştırma -> kuralları işle (min) -> birleştir (max) -> centroid -> renk
pipeline.py yalnızca triyaj_yap(hasta) fonksiyonunu çağırır.
"""

from src.core.modeller import TriyajSonucu, aciliyetten_renk
from src.fuzzy.bulaniklastirma import bulaniklastir
from src.fuzzy.durulastirma import centroid
from src.fuzzy.mamdani import birlestir, kurallari_isle


def triyaj_yap(hasta):
    """Hastanın vital bulgularından aciliyet (0-100) ve triyaj rengini hesaplar."""
    uyelikler = bulaniklastir(hasta)                 # 1. bulanıklaştırma
    kural_gucleri = kurallari_isle(uyelikler)        # 2. kural gücleri (VE = min)
    birlesik = birlestir(kural_gucleri)              # 3. kesme (min) + birleştirme (max)
    aciliyet = round(centroid(birlesik), 2)          # 4. durulaştırma
    return TriyajSonucu(
        aciliyet=aciliyet,
        renk=aciliyetten_renk(aciliyet),
        uyelik_dereceleri=uyelikler,
        kural_gucleri=kural_gucleri,
        birlesik_cikis=birlesik,
    )
