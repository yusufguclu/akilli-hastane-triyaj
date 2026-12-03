"""
Bulanıklaştırma (Modül 5).

Hastanın 5 sayısal vital bulgusunu (keskin değer) her terim için bir üyelik derecesine çevirir.
Hafta 11, "bulanıklaştırma" ve basınç örneği slaytları.
"""

from src.fuzzy.uyelik import uyelik_hesapla

# Giriş değişkenleri ve terimleri. Üçgen [a, b, c], yamuk [a, b, c, d].
# Kaynak: docs/roller/rol9_bulanik.md Bölüm 3.
GIRIS_KUMELERI = {
    "ates": {                                   # °C
        "normal": [34, 34, 37.0, 37.8],
        "hafif":  [37.2, 38.0, 38.8],
        "yuksek": [38.3, 39.5, 42, 42],
    },
    "nabiz": {                                  # atım/dk
        "dusuk":  [30, 30, 45, 60],
        "normal": [50, 65, 90, 105],
        "yuksek": [90, 130, 200, 200],
    },
    "spo2": {                                   # %
        "kritik": [70, 70, 85, 90],
        "dusuk":  [88, 92, 95],
        "normal": [93, 96, 100, 100],
    },
    "tansiyon_sistolik": {                      # mmHg
        "dusuk":  [60, 60, 85, 100],
        "normal": [90, 110, 130, 145],
        "yuksek": [135, 170, 240, 240],
    },
    "agri": {                                   # 0-10
        "hafif":    [0, 0, 2, 4],
        "orta":     [3, 5, 7],
        "siddetli": [6, 8, 10, 10],
    },
}

# Çıkış değişkeni: aciliyet, evren 0..100
CIKIS_KUMELERI = {
    "dusuk":  [0, 0, 20, 40],
    "orta":   [30, 50, 70],
    "yuksek": [60, 80, 100, 100],
}


def degiskeni_bulaniklastir(deger, kumeler):
    """Tek bir keskin değerin her terimdeki üyelik derecesini döndürür. Ör. {"normal": 0.0, "hafif": 0.375, ...}"""
    sonuc = {}
    for terim, noktalar in kumeler.items():
        sonuc[terim] = uyelik_hesapla(deger, noktalar)
    return sonuc


def bulaniklastir(hasta):
    """
    Hastanın 5 vital bulgusunu bulanıklaştırır.
    Dönüş: {"ates": {"normal": 0.0, "hafif": 0.375, "yuksek": 0.167}, "nabiz": {...}, ...}
    """
    uyelikler = {}
    for degisken, kumeler in GIRIS_KUMELERI.items():
        deger = getattr(hasta.vital, degisken)       # ör. hasta.vital.ates
        uyelikler[degisken] = degiskeni_bulaniklastir(deger, kumeler)
    return uyelikler
