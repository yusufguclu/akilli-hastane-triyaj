"""
Mamdani kural tabanı ve min-max çıkarım (Modül 5).

- Kuralın ateşleme gücü: koşullar VE ile bağlı -> min
- Kuralın çıkış kümesini kesme (implication): min(guc, mu_cikis(x))
- Kuralları birleştirme (aggregation): her x için max
Hafta 11 klima ödevi ("Ilımlı VE Orta -> Fan Orta", güç = min) ve Mamdani min-max slaytları.
"""

from src.fuzzy.bulaniklastirma import CIKIS_KUMELERI
from src.fuzzy.uyelik import uyelik_hesapla

# Kural yapısı: {"kimlik": "R1", "kosullar": {degisken: terim, ...}, "cikis": aciliyet_terimi, "aciklama": "..."}
# Tasarım fikri:
#   - Tehlikeli KOMBİNASYONLAR -> yuksek (şok, sepsis, solunum yetmezliği...)
#   - TEK anormal bulgu, eşlik eden bulgu stabilse -> orta
#     (Koşula "nabiz normal" gibi bir eş bulgu ekledik. Böylece ağır hastada bu "orta" kurallar
#      yuksek kurallarıyla aynı anda tam güçle ateşlenip centroid'i aşağı çekmez.)
#   - Her şey normal / sadece hafif ateş -> dusuk
KURALLAR = [
    # --- Yüksek aciliyet (KIRMIZI'ya iten kurallar) ---
    {"kimlik": "R1",  "kosullar": {"spo2": "kritik"}, "cikis": "yuksek",
     "aciklama": "Oksijen kritik düşük"},
    {"kimlik": "R2",  "kosullar": {"tansiyon_sistolik": "dusuk", "nabiz": "yuksek"}, "cikis": "yuksek",
     "aciklama": "Şok tablosu (düşük tansiyon + taşikardi)"},
    {"kimlik": "R3",  "kosullar": {"tansiyon_sistolik": "dusuk", "nabiz": "dusuk"}, "cikis": "yuksek",
     "aciklama": "Düşük tansiyon + bradikardi"},
    {"kimlik": "R4",  "kosullar": {"spo2": "dusuk", "nabiz": "yuksek"}, "cikis": "yuksek",
     "aciklama": "Solunum sıkıntısı (düşük oksijen + taşikardi)"},
    {"kimlik": "R5",  "kosullar": {"ates": "yuksek", "nabiz": "yuksek"}, "cikis": "yuksek",
     "aciklama": "Sepsis şüphesi (yüksek ateş + taşikardi)"},
    {"kimlik": "R6",  "kosullar": {"ates": "yuksek", "tansiyon_sistolik": "dusuk"}, "cikis": "yuksek",
     "aciklama": "Septik şok şüphesi"},
    {"kimlik": "R7",  "kosullar": {"ates": "yuksek", "spo2": "dusuk"}, "cikis": "yuksek",
     "aciklama": "Ağır enfeksiyon + düşük oksijen"},
    {"kimlik": "R8",  "kosullar": {"agri": "siddetli", "nabiz": "yuksek"}, "cikis": "yuksek",
     "aciklama": "Şiddetli ağrı + taşikardi"},
    {"kimlik": "R9",  "kosullar": {"agri": "siddetli", "tansiyon_sistolik": "dusuk"}, "cikis": "yuksek",
     "aciklama": "Şiddetli ağrı + düşük tansiyon (iç kanama şüphesi)"},
    {"kimlik": "R10", "kosullar": {"agri": "siddetli", "tansiyon_sistolik": "yuksek"}, "cikis": "yuksek",
     "aciklama": "Şiddetli ağrı + yüksek tansiyon"},
    {"kimlik": "R11", "kosullar": {"nabiz": "dusuk", "spo2": "dusuk"}, "cikis": "yuksek",
     "aciklama": "Bradikardi + düşük oksijen"},

    # --- Orta aciliyet (tek anormal bulgu, eş bulgu stabil) ---
    {"kimlik": "R12", "kosullar": {"spo2": "dusuk", "nabiz": "normal"}, "cikis": "orta",
     "aciklama": "Hafif düşük oksijen, nabız normal"},
    {"kimlik": "R13", "kosullar": {"tansiyon_sistolik": "dusuk", "nabiz": "normal"}, "cikis": "orta",
     "aciklama": "Düşük tansiyon, nabız normal"},
    {"kimlik": "R14", "kosullar": {"tansiyon_sistolik": "yuksek", "agri": "hafif"}, "cikis": "orta",
     "aciklama": "Yüksek tansiyon, ağrı hafif"},
    {"kimlik": "R15", "kosullar": {"nabiz": "yuksek", "tansiyon_sistolik": "normal"}, "cikis": "orta",
     "aciklama": "Taşikardi, tansiyon normal"},
    {"kimlik": "R16", "kosullar": {"nabiz": "dusuk", "tansiyon_sistolik": "normal"}, "cikis": "orta",
     "aciklama": "Bradikardi, tansiyon normal"},
    {"kimlik": "R17", "kosullar": {"ates": "yuksek", "nabiz": "normal"}, "cikis": "orta",
     "aciklama": "Yüksek ateş, nabız normal"},
    {"kimlik": "R18", "kosullar": {"agri": "orta", "nabiz": "normal"}, "cikis": "orta",
     "aciklama": "Orta şiddette ağrı, nabız normal"},
    {"kimlik": "R19", "kosullar": {"agri": "siddetli", "nabiz": "normal"}, "cikis": "orta",
     "aciklama": "Şiddetli ağrı, nabız normal"},
    {"kimlik": "R20", "kosullar": {"nabiz": "yuksek", "tansiyon_sistolik": "yuksek"}, "cikis": "orta",
     "aciklama": "Taşikardi + yüksek tansiyon"},
    {"kimlik": "R21", "kosullar": {"nabiz": "dusuk", "tansiyon_sistolik": "yuksek"}, "cikis": "orta",
     "aciklama": "Bradikardi + yüksek tansiyon"},

    # --- Düşük aciliyet (YESIL'e iten kurallar) ---
    {"kimlik": "R22", "kosullar": {"ates": "hafif", "nabiz": "normal", "agri": "hafif"}, "cikis": "dusuk",
     "aciklama": "Sadece hafif ateş, diğer bulgular stabil"},
    {"kimlik": "R23", "kosullar": {"ates": "normal", "nabiz": "normal", "spo2": "normal",
                                   "tansiyon_sistolik": "normal", "agri": "hafif"}, "cikis": "dusuk",
     "aciklama": "Tüm bulgular normal"},
]


def kural_gucu(kural, uyelikler):
    """
    Bir kuralın ateşleme gücü: koşullardaki üyelik derecelerinin minimumu (VE = min).
    Ör. "ates hafif (0.375) VE nabiz normal (1.0)" -> min(0.375, 1.0) = 0.375
    """
    guc = 1.0
    for degisken, terim in kural["kosullar"].items():
        derece = uyelikler[degisken][terim]
        guc = min(guc, derece)
    return guc


def kurallari_isle(uyelikler, kurallar=KURALLAR):
    """
    Tüm kuralların gücünü hesaplar; sadece ateşlenenleri (guc > 0) döndürür.
    Dönüş: [{"kural": "R3", "guc": 0.3, "cikis_terimi": "orta"}, ...]
    """
    kural_gucleri = []
    for kural in kurallar:
        guc = kural_gucu(kural, uyelikler)
        if guc > 0:
            kural_gucleri.append({"kural": kural["kimlik"], "guc": guc, "cikis_terimi": kural["cikis"]})
    return kural_gucleri


def birlestir(kural_gucleri, cikis_kumeleri=CIKIS_KUMELERI, adim=1):
    """
    Mamdani min-max: her x (0..100) için
        mu(x) = max over kurallar [ min(guc, mu_cikis_terimi(x)) ]
    min -> kuralın çıkış kümesini kendi gücü hizasından keser,
    max -> kesilmiş kümeleri üst üste koyup dış sınırı alır.
    Dönüş: [(x, mu), ...]  (GUI grafiği ve centroid için)
    """
    birlesik = []
    x = 0
    while x <= 100:
        mu = 0.0
        for kayit in kural_gucleri:
            noktalar = cikis_kumeleri[kayit["cikis_terimi"]]
            kesilmis = min(kayit["guc"], uyelik_hesapla(x, noktalar))   # kesme (min)
            mu = max(mu, kesilmis)                                     # birleştirme (max)
        birlesik.append((x, mu))
        x += adim
    return birlesik
